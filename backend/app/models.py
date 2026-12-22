from sqlalchemy import String,Text,Integer,Float,Boolean,DateTime,ForeignKey,JSON
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,relationship
from datetime import datetime,timezone
def now(): return datetime.now(timezone.utc)
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__="users"
    id:Mapped[int]=mapped_column(primary_key=True)
    email:Mapped[str]=mapped_column(String(255),unique=True,index=True)
    password_hash:Mapped[str]=mapped_column(String(255))
    name:Mapped[str]=mapped_column(String(255),default="")
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    business=relationship("Business",back_populates="owner",uselist=False,cascade="all, delete-orphan")
class Business(Base):
    __tablename__="businesses"
    id:Mapped[int]=mapped_column(primary_key=True)
    owner_id:Mapped[int]=mapped_column(ForeignKey("users.id"),unique=True)
    name:Mapped[str]=mapped_column(String(255))
    slug:Mapped[str]=mapped_column(String(255),unique=True,index=True)
    category:Mapped[str]=mapped_column(String(120),default="Business")
    description:Mapped[str]=mapped_column(Text,default="")
    greeting:Mapped[str]=mapped_column(Text,default="Assalam o Alaikum! How can I help you today?")
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    owner=relationship("User",back_populates="business")
    documents=relationship("Document",back_populates="business",cascade="all, delete-orphan")
    sessions=relationship("ChatSession",back_populates="business",cascade="all, delete-orphan")
    leads=relationship("Lead",back_populates="business",cascade="all, delete-orphan")
class Document(Base):
    __tablename__="documents"
    id:Mapped[int]=mapped_column(primary_key=True)
    business_id:Mapped[int]=mapped_column(ForeignKey("businesses.id"),index=True)
    title:Mapped[str]=mapped_column(String(255))
    source_type:Mapped[str]=mapped_column(String(50),default="text")
    content:Mapped[str]=mapped_column(Text)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    business=relationship("Business",back_populates="documents")
    chunks=relationship("Chunk",back_populates="document",cascade="all, delete-orphan")
class Chunk(Base):
    __tablename__="chunks"
    id:Mapped[int]=mapped_column(primary_key=True)
    document_id:Mapped[int]=mapped_column(ForeignKey("documents.id"),index=True)
    business_id:Mapped[int]=mapped_column(ForeignKey("businesses.id"),index=True)
    text:Mapped[str]=mapped_column(Text)
    position:Mapped[int]=mapped_column(Integer,default=0)
    document=relationship("Document",back_populates="chunks")
class ChatSession(Base):
    __tablename__="chat_sessions"
    id:Mapped[int]=mapped_column(primary_key=True)
    business_id:Mapped[int]=mapped_column(ForeignKey("businesses.id"),index=True)
    visitor_id:Mapped[str]=mapped_column(String(120),default="anonymous")
    channel:Mapped[str]=mapped_column(String(50),default="widget")
    needs_human:Mapped[bool]=mapped_column(Boolean,default=False)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    business=relationship("Business",back_populates="sessions")
    messages=relationship("Message",back_populates="session",cascade="all, delete-orphan",order_by="Message.id")
class Message(Base):
    __tablename__="messages"
    id:Mapped[int]=mapped_column(primary_key=True)
    session_id:Mapped[int]=mapped_column(ForeignKey("chat_sessions.id"),index=True)
    role:Mapped[str]=mapped_column(String(20))
    content:Mapped[str]=mapped_column(Text)
    confidence:Mapped[float]=mapped_column(Float,default=0.0)
    is_unanswered:Mapped[bool]=mapped_column(Boolean,default=False)
    citations:Mapped[list]=mapped_column(JSON,default=list)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    session=relationship("ChatSession",back_populates="messages")
class Lead(Base):
    __tablename__="leads"
    id:Mapped[int]=mapped_column(primary_key=True)
    business_id:Mapped[int]=mapped_column(ForeignKey("businesses.id"),index=True)
    session_id:Mapped[int]=mapped_column(ForeignKey("chat_sessions.id"),nullable=True)
    name:Mapped[str]=mapped_column(String(255),default="")
    email:Mapped[str]=mapped_column(String(255),default="")
    phone:Mapped[str]=mapped_column(String(80),default="")
    message:Mapped[str]=mapped_column(Text,default="")
    source:Mapped[str]=mapped_column(String(50),default="chat")
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    business=relationship("Business",back_populates="leads")
