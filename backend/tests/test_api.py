import os, tempfile
os.environ["DATABASE_URL"] = "sqlite:///" + tempfile.mktemp(suffix=".db")
os.environ["SEED_DEMO"] = "true"
from fastapi.testclient import TestClient
from app.main import app
from app.retrieval import chunk_text, retrieve

client = TestClient(app)

def register(email, biz):
    r = client.post("/api/auth/register", json={"name":"Owner","email":email,"password":"Password123",
        "business_name":biz,"category":"Cafe","description":"test"})
    assert r.status_code == 200, r.text
    return r.json()

def auth(token): return {"Authorization": f"Bearer {token}"}

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_demo_login_and_seed_chat():
    r = client.post("/api/auth/login", json={"email":"demo@agentora.example","password":"Demo1234!"})
    assert r.status_code == 200
    assert r.json()["business"]["slug"] == "demo-hotel"
    chat = client.post("/api/public/demo-hotel/chat", json={"message":"What is the price of a deluxe room per night?"})
    assert chat.status_code == 200
    body = chat.json()
    assert "18000" in body["answer"] and body["citations"] and not body["unanswered"]

def test_register_login_wrong_password():
    data = register("a@example.com", "Alpha Cafe")
    assert data["business"]["slug"] == "alpha-cafe"
    bad = client.post("/api/auth/login", json={"email":"a@example.com","password":"wrong-password"})
    assert bad.status_code == 401
    me = client.get("/api/me", headers=auth(data["token"]))
    assert me.json()["business"]["name"] == "Alpha Cafe"

def test_tenant_isolation():
    a = register("tenant-a@example.com", "Tenant A Hotel")
    b = register("tenant-b@example.com", "Tenant B Hotel")
    doc = client.post("/api/documents", headers=auth(a["token"]),
        json={"title":"A secret menu","content":"Tenant A secret dish is mango kulfi for 500 rupees."})
    assert doc.status_code == 200
    doc_id = doc.json()["id"]
    # B cannot see or delete A's document
    assert all(d["id"] != doc_id for d in client.get("/api/documents", headers=auth(b["token"])).json())
    assert client.delete(f"/api/documents/{doc_id}", headers=auth(b["token"])).status_code == 404
    # B's public chat must not answer from A's knowledge
    chat = client.post(f"/api/public/{b['business']['slug']}/chat",
                       json={"message":"What is the price of mango kulfi secret dish?"})
    assert "500" not in chat.json()["answer"]
    # B's leads/analytics are separate
    assert client.get("/api/leads", headers=auth(b["token"])).json() == []

def test_chunking_and_retrieval():
    chunks = chunk_text("Breakfast is served at 7 AM. " * 40)
    assert len(chunks) >= 2
    class C: pass
    objs=[]
    for i,txt in enumerate(["Room price is 12000 rupees per night.","Parking is free for guests."]):
        c=C(); c.id=i; c.text=txt; objs.append(c)
    ranked = retrieve("room price per night", objs)
    assert ranked and ranked[0][1].id == 0 and ranked[0][0] > 0.1

def test_document_chat_citation_unanswered_and_lead():
    data = register("owner2@example.com", "Beta Clinic")
    slug = data["business"]["slug"]
    client.post("/api/documents", headers=auth(data["token"]),
        json={"title":"Timings","content":"Beta Clinic is open Monday to Saturday from 9 AM to 9 PM. Consultation fee is 2000 rupees."})
    ok = client.post(f"/api/public/{slug}/chat", json={"message":"What are clinic timings and consultation fee?"})
    assert "2000" in ok.json()["answer"] and ok.json()["citations"]
    unknown = client.post(f"/api/public/{slug}/chat",
        json={"message":"Do you repair aeroplane engines in space?"})
    assert unknown.json()["unanswered"] is True
    # lead via contact details in chat
    lead_chat = client.post(f"/api/public/{slug}/chat",
        json={"message":"Please contact me, my email is customer@example.com and phone is +92 300 1234567"})
    assert lead_chat.json()["lead_id"] is not None
    # explicit lead endpoint
    lead = client.post(f"/api/public/{slug}/leads",
        json={"name":"Ali","phone":"+923001234567","message":"Need appointment"})
    assert lead.status_code == 200
    leads = client.get("/api/leads", headers=auth(data["token"])).json()
    assert len(leads) == 2
    analytics = client.get("/api/analytics", headers=auth(data["token"])).json()
    assert analytics["total_leads"] == 2 and analytics["unanswered"] >= 1
    assert analytics["total_chats"] >= 1 and analytics["documents"] == 1
    chats = client.get("/api/chats", headers=auth(data["token"])).json()
    assert chats and any(c["needs_human"] for c in chats)

def test_widget_config():
    r = client.get("/api/public/demo-hotel/config")
    assert r.status_code == 200 and "DEMO" in r.json()["business"]["name"]
    assert client.get("/api/public/nope/config").status_code == 404
