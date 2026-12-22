import httpx
from .config import GEMINI_API_KEY,OPENAI_API_KEY
def llm_answer(question:str,contexts:list[str]):
    """Return LLM answer only if a key is configured; otherwise None (extractive fallback)."""
    prompt=("Answer the customer question using ONLY the business knowledge below. "
            "Reply in the same language as the question (English or Roman Urdu). "
            "If the knowledge does not contain the answer, say you do not know and offer to take contact details.\n\n"
            "Knowledge:\n" + "\n---\n".join(contexts) + f"\n\nQuestion: {question}")
    try:
        if GEMINI_API_KEY:
            r=httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}",
                json={"contents":[{"parts":[{"text":prompt}]}]},timeout=20)
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        if OPENAI_API_KEY:
            r=httpx.post("https://api.openai.com/v1/chat/completions",
                headers={"Authorization":f"Bearer {OPENAI_API_KEY}"},
                json={"model":"gpt-4o-mini","messages":[{"role":"user","content":prompt}]},timeout=20)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    except Exception:
        return None
    return None
