# LinkedIn post — Agentora

Attach: `agentora-linkedin-demo.mp4` (39s demo video) or
`agentora-linkedin-1200x627.png` / `agentora-linkedin-1080x1080.png`.

Note: the video is a captioned walkthrough graphic built from the real demo
flow and real demo answers — it is not a screen recording.

---

## Ready-to-paste caption

🚀 Introducing Agentora — a Multi-Business AI Support & Sales Platform

Local businesses lose customers every day to unanswered questions: room prices at midnight, clinic timings on a Sunday, a cafe menu nobody replies to. Agentora turns a business's own website content and PDFs into an AI assistant that answers customers 24/7 — and captures the lead instead of losing it.

What I built:

💬 Customer chat in English and Roman Urdu, answered only from the business's own knowledge base — with citations to the source document
🎯 Automatic lead capture when a customer shares a phone number or email in chat
📚 Knowledge base with text + PDF upload, chunking and retrieval
📊 Owner dashboard with chats inbox, leads, analytics and human-handover flags for unanswered questions
🔌 Embeddable website chat widget + a Flutter owner app

One honest engineering detail I'm proud of: Agentora does not fake AI. By default it uses TF-IDF retrieval with extractive, cited answers. LLM-generated RAG answers activate only when the business configures its own Gemini/OpenAI key — and weak matches are flagged for a human instead of being invented.

Tech stack: FastAPI · React · Flutter · SQLAlchemy · scikit-learn · Docker
Multi-tenant isolation and the full chat → lead → analytics flow are covered by an automated test suite.

The demo in this video uses a clearly-labeled DEMO hotel — no invented customers, just the real product flow.

GitHub: https://github.com/httpsasad/agentora

If you run a hotel, cafe, clinic or any local business and want an assistant like this for your customers, let's connect. 🤝

#AI #Chatbots #AIAgents #FastAPI #React #Flutter #SaaS #BuildInPublic #SoftwareEngineering
