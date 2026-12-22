import re, io
from collections import Counter
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker, Session
from .config import DATABASE_URL, SEED_DEMO
from .models import Base, User, Business, Document, Chunk, ChatSession, Message, Lead
from .security import hash_password, verify_password, create_token, decode_token
from .retrieval import chunk_text, retrieve
from .llm import llm_answer

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
Base.metadata.create_all(engine)
app = FastAPI(title="Agentora API", version="1.0.0",
              description="Multi-business AI support & sales agent. TF-IDF retrieval fallback; LLM RAG only when a key is configured.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
bearer = HTTPBearer(auto_error=False)

def db():
    s = SessionLocal()
    try: yield s
    finally: s.close()

def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "business"

# ---------- schemas ----------
class RegisterIn(BaseModel):
    name: str = ""; email: EmailStr; password: str
    business_name: str; category: str = "Business"; description: str = ""
class LoginIn(BaseModel):
    email: EmailStr; password: str
class BusinessIn(BaseModel):
    name: str; category: str = "Business"; description: str = ""; greeting: str = "Assalam o Alaikum! How can I help you today?"
class DocIn(BaseModel):
    title: str; content: str; source_type: str = "text"
class ChatIn(BaseModel):
    message: str; visitor_id: str = "anonymous"; session_id: int | None = None; channel: str = "widget"
class LeadIn(BaseModel):
    name: str = ""; email: str = ""; phone: str = ""; message: str = ""; session_id: int | None = None

# ---------- helpers ----------
def current_user(creds: HTTPAuthorizationCredentials = Depends(bearer), s: Session = Depends(db)):
    if not creds: raise HTTPException(401, "Login required")
    uid = decode_token(creds.credentials)
    if not uid: raise HTTPException(401, "Invalid or expired token")
    user = s.get(User, uid)
    if not user: raise HTTPException(401, "User not found")
    return user

def my_business(user: User, s: Session) -> Business:
    b = s.scalar(select(Business).where(Business.owner_id == user.id))
    if not b: raise HTTPException(404, "Business not found")
    return b

def biz_out(b: Business):
    return {"id": b.id, "name": b.name, "slug": b.slug, "category": b.category,
            "description": b.description, "greeting": b.greeting}

def add_document(s: Session, business: Business, title: str, content: str, source_type="text"):
    doc = Document(business_id=business.id, title=title, content=content, source_type=source_type)
    s.add(doc); s.flush()
    for i, piece in enumerate(chunk_text(content)):
        s.add(Chunk(document_id=doc.id, business_id=business.id, text=piece, position=i))
    s.commit(); s.refresh(doc)
    return doc

def doc_out(s: Session, d: Document):
    count = s.scalar(select(func.count(Chunk.id)).where(Chunk.document_id == d.id)) or 0
    return {"id": d.id, "title": d.title, "source_type": d.source_type, "chunks": count,
            "preview": d.content[:240], "created_at": str(d.created_at)}

def seed_demo():
    s = SessionLocal()
    try:
        if s.scalar(select(User).where(User.email == "demo@agentora.example")):
            return
        user = User(email="demo@agentora.example", password_hash=hash_password("Demo1234!"), name="Demo Owner")
        s.add(user); s.flush()
        biz = Business(owner_id=user.id, name="DEMO Grand Hotel", slug="demo-hotel", category="Hotel",
                       description="DEMO business for trying Agentora. Not a real hotel.",
                       greeting="Assalam o Alaikum! Welcome to DEMO Grand Hotel. How can I help you today?")
        s.add(biz); s.commit(); s.refresh(biz)
        docs = [
            ("Rooms and prices (DEMO)",
             "DEMO Grand Hotel room prices. A standard room costs 12000 rupees per night. "
             "A deluxe room costs 18000 rupees per night. A family suite costs 28000 rupees per night. "
             "Breakfast is included in the deluxe room and the family suite. Check-in time is 2 PM and check-out time is 12 PM. "
             "Early check-in is available for 3000 rupees subject to room availability."),
            ("Facilities and booking (DEMO)",
             "DEMO Grand Hotel facilities include free Wi-Fi in every room, free parking for guests, a restaurant open from 7 AM to 11 PM, "
             "and room service available 24 hours. To book a room, share your name, phone number, check-in date and number of guests. "
             "We confirm bookings on phone and WhatsApp. Cancellation is free up to 24 hours before check-in. "
             "Pets are not allowed in the hotel. The hotel is a 10 minute drive from the airport and airport pickup costs 2500 rupees."),
            ("Roman Urdu madad (DEMO)",
             "Agar aap ko kamra book karna hai to apna naam, phone number aur tareekh bata dein. "
             "Kamray ki qeemat standard room ke liye 12000 rupay fi raat hai. Nashta deluxe room mein shamil hai. "
             "Check-in dopehar 2 bajay hai aur check-out 12 bajay hai."),
        ]
        for title, content in docs:
            add_document(s, biz, title, content, "demo")
    finally:
        s.close()

if SEED_DEMO:
    seed_demo()

# ---------- routes ----------
@app.get("/health")
def health(): return {"status": "ok", "service": "agentora"}

@app.post("/api/auth/register")
def register(body: RegisterIn, s: Session = Depends(db)):
    if len(body.password) < 8: raise HTTPException(400, "Password must be at least 8 characters")
    if s.scalar(select(User).where(User.email == body.email.lower())):
        raise HTTPException(400, "Email already registered")
    user = User(email=body.email.lower(), password_hash=hash_password(body.password), name=body.name)
    s.add(user); s.flush()
    base = slugify(body.business_name); slug = base; n = 2
    while s.scalar(select(Business).where(Business.slug == slug)):
        slug = f"{base}-{n}"; n += 1
    biz = Business(owner_id=user.id, name=body.business_name, slug=slug, category=body.category, description=body.description)
    s.add(biz); s.commit()
    return {"token": create_token(user.id), "user": {"id": user.id, "email": user.email, "name": user.name}, "business": biz_out(biz)}

@app.post("/api/auth/login")
def login(body: LoginIn, s: Session = Depends(db)):
    user = s.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    return {"token": create_token(user.id), "user": {"id": user.id, "email": user.email, "name": user.name},
            "business": biz_out(my_business(user, s))}

@app.get("/api/me")
def me(user: User = Depends(current_user), s: Session = Depends(db)):
    return {"user": {"id": user.id, "email": user.email, "name": user.name}, "business": biz_out(my_business(user, s))}

@app.put("/api/business")
def update_business(body: BusinessIn, user: User = Depends(current_user), s: Session = Depends(db)):
    b = my_business(user, s)
    b.name, b.category, b.description, b.greeting = body.name, body.category, body.description, body.greeting
    s.commit(); return biz_out(b)

@app.get("/api/documents")
def list_docs(user: User = Depends(current_user), s: Session = Depends(db)):
    b = my_business(user, s)
    docs = s.scalars(select(Document).where(Document.business_id == b.id).order_by(Document.id.desc())).all()
    return [doc_out(s, d) for d in docs]

@app.post("/api/documents")
def create_doc(body: DocIn, user: User = Depends(current_user), s: Session = Depends(db)):
    if not body.content.strip(): raise HTTPException(400, "Content is empty")
    doc = add_document(s, my_business(user, s), body.title, body.content, body.source_type)
    return doc_out(s, doc)

@app.post("/api/documents/upload-pdf")
async def upload_pdf(file: UploadFile = File(...), title: str = Form(""),
                     user: User = Depends(current_user), s: Session = Depends(db)):
    if not file.filename.lower().endswith(".pdf"): raise HTTPException(400, "Only PDF files are supported")
    data = await file.read()
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        text = "\n".join((p.extract_text() or "") for p in reader.pages).strip()
    except Exception as e:
        raise HTTPException(400, f"Could not read PDF: {e}")
    if not text: raise HTTPException(400, "No text could be extracted from this PDF")
    doc = add_document(s, my_business(user, s), title or file.filename, text, "pdf")
    return doc_out(s, doc)

@app.delete("/api/documents/{doc_id}")
def delete_doc(doc_id: int, user: User = Depends(current_user), s: Session = Depends(db)):
    b = my_business(user, s)
    doc = s.scalar(select(Document).where(Document.id == doc_id, Document.business_id == b.id))
    if not doc: raise HTTPException(404, "Document not found")
    s.delete(doc); s.commit(); return {"deleted": doc_id}

@app.get("/api/public/{slug}/config")
def public_config(slug: str, s: Session = Depends(db)):
    b = s.scalar(select(Business).where(Business.slug == slug))
    if not b: raise HTTPException(404, "Business not found")
    return {"business": biz_out(b), "widget_title": b.name}

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_RE = re.compile(r"(?:\+?\d[\d\s-]{8,}\d)")

@app.post("/api/public/{slug}/chat")
def public_chat(slug: str, body: ChatIn, s: Session = Depends(db)):
    b = s.scalar(select(Business).where(Business.slug == slug))
    if not b: raise HTTPException(404, "Business not found")
    session = None
    if body.session_id:
        session = s.scalar(select(ChatSession).where(ChatSession.id == body.session_id, ChatSession.business_id == b.id))
    if not session:
        session = ChatSession(business_id=b.id, visitor_id=body.visitor_id, channel=body.channel)
        s.add(session); s.flush()
    s.add(Message(session_id=session.id, role="user", content=body.message)); s.flush()

    # lead capture from contact details mentioned in chat
    lead_created = None
    email_m = EMAIL_RE.search(body.message); phone_m = PHONE_RE.search(body.message)
    if email_m or phone_m:
        lead = Lead(business_id=b.id, session_id=session.id,
                    email=email_m.group(0) if email_m else "",
                    phone=re.sub(r"\s+", "", phone_m.group(0)) if phone_m else "",
                    message=body.message, source="chat")
        s.add(lead); s.flush(); lead_created = lead.id

    chunks = s.scalars(select(Chunk).where(Chunk.business_id == b.id)).all()
    ranked = retrieve(body.message, chunks, top_k=3)
    best_score = ranked[0][0] if ranked else 0.0
    citations, answer, unanswered, mode = [], "", False, "tfidf-retrieval"
    if ranked and best_score >= 0.08:
        contexts = [c.text for score, c in ranked if score >= 0.05]
        citations = [{"document": c.document.title, "chunk_id": c.id, "score": round(float(score), 3)}
                     for score, c in ranked if score >= 0.05]
        generated = llm_answer(body.message, contexts)
        if generated:
            answer = generated; mode = "llm-rag"
        else:
            # extractive fallback: return the best-matching knowledge chunk verbatim
            answer = ranked[0][1].text
        if lead_created:
            answer += "\n\nThank you, I have saved your contact details. Our team will contact you soon."
    else:
        unanswered = True
        session.needs_human = True
        answer = ("Sorry, I do not have this information yet. Please share your name and phone number "
                  "or email and our team will contact you. / Maazrat, ye maloomat abhi mere paas nahi hain. "
                  "Apna naam aur phone number bata dein, hamari team rabta karegi.")
    msg = Message(session_id=session.id, role="assistant", content=answer,
                  confidence=float(best_score), is_unanswered=unanswered, citations=citations)
    s.add(msg); s.commit()
    return {"session_id": session.id, "answer": answer, "confidence": round(float(best_score), 3),
            "unanswered": unanswered, "citations": citations, "lead_id": lead_created,
            "mode": mode}

@app.post("/api/public/{slug}/leads")
def public_lead(slug: str, body: LeadIn, s: Session = Depends(db)):
    b = s.scalar(select(Business).where(Business.slug == slug))
    if not b: raise HTTPException(404, "Business not found")
    if not body.email and not body.phone: raise HTTPException(400, "Email or phone is required")
    lead = Lead(business_id=b.id, session_id=body.session_id, name=body.name, email=body.email,
                phone=body.phone, message=body.message, source="form")
    s.add(lead); s.commit(); s.refresh(lead)
    return {"id": lead.id, "status": "captured"}

@app.get("/api/chats")
def chats(user: User = Depends(current_user), s: Session = Depends(db)):
    b = my_business(user, s)
    sessions = s.scalars(select(ChatSession).where(ChatSession.business_id == b.id)
                          .order_by(ChatSession.id.desc())).all()
    out = []
    for sess in sessions:
        msgs = [{"role": m.role, "content": m.content, "confidence": m.confidence,
                 "is_unanswered": m.is_unanswered, "citations": m.citations or [],
                 "created_at": str(m.created_at)} for m in sess.messages]
        out.append({"id": sess.id, "visitor_id": sess.visitor_id, "channel": sess.channel,
                    "needs_human": sess.needs_human, "created_at": str(sess.created_at), "messages": msgs})
    return out

@app.get("/api/leads")
def leads(user: User = Depends(current_user), s: Session = Depends(db)):
    b = my_business(user, s)
    rows = s.scalars(select(Lead).where(Lead.business_id == b.id).order_by(Lead.id.desc())).all()
    return [{"id": l.id, "name": l.name, "email": l.email, "phone": l.phone, "message": l.message,
             "source": l.source, "session_id": l.session_id, "created_at": str(l.created_at)} for l in rows]

@app.get("/api/analytics")
def analytics(user: User = Depends(current_user), s: Session = Depends(db)):
    b = my_business(user, s)
    session_ids = select(ChatSession.id).where(ChatSession.business_id == b.id)
    total_chats = s.scalar(select(func.count(ChatSession.id)).where(ChatSession.business_id == b.id)) or 0
    total_messages = s.scalar(select(func.count(Message.id)).where(Message.session_id.in_(session_ids))) or 0
    total_leads = s.scalar(select(func.count(Lead.id)).where(Lead.business_id == b.id)) or 0
    unanswered = s.scalar(select(func.count(Message.id)).where(
        Message.session_id.in_(session_ids), Message.is_unanswered == True)) or 0  # noqa: E712
    needs_human = s.scalar(select(func.count(ChatSession.id)).where(
        ChatSession.business_id == b.id, ChatSession.needs_human == True)) or 0  # noqa: E712
    docs = s.scalar(select(func.count(Document.id)).where(Document.business_id == b.id)) or 0
    questions = s.scalars(select(Message.content).where(
        Message.session_id.in_(session_ids), Message.role == "user")).all()
    top = [{"question": q, "count": c} for q, c in Counter(questions).most_common(5)]
    return {"total_chats": total_chats, "total_messages": total_messages, "total_leads": total_leads,
            "unanswered": unanswered, "needs_human": needs_human, "documents": docs, "top_questions": top}
