import os
DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./agentora.db")
JWT_SECRET=os.getenv("JWT_SECRET","dev-only-change-me-in-production")
SEED_DEMO=os.getenv("SEED_DEMO","true").lower()=="true"
GEMINI_API_KEY=os.getenv("GEMINI_API_KEY","")
OPENAI_API_KEY=os.getenv("OPENAI_API_KEY","")
