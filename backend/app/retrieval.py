import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
def chunk_text(text:str,size:int=600,overlap:int=100):
    text=re.sub(r"\s+"," ",text or "").strip()
    if not text: return []
    # sentence-aware packing
    sentences=re.split(r"(?<=[.!?])\s+",text)
    chunks=[]; cur=""
    for s in sentences:
        if len(cur)+len(s)+1<=size: cur=(cur+" "+s).strip()
        else:
            if cur: chunks.append(cur)
            cur=s
            while len(cur)>size:
                chunks.append(cur[:size]); cur=cur[size-overlap:]
    if cur: chunks.append(cur)
    return chunks
def retrieve(question:str,chunks,top_k:int=3):
    """chunks: list of objects with .text,.id,.document ; returns [(score,chunk)]"""
    if not chunks: return []
    texts=[c.text for c in chunks]
    try:
        vec=TfidfVectorizer(stop_words="english",ngram_range=(1,2))
        matrix=vec.fit_transform(texts+[question])
    except ValueError:
        return []
    sims=cosine_similarity(matrix[-1],matrix[:-1])[0]
    ranked=sorted(zip(sims,chunks),key=lambda x:x[0],reverse=True)[:top_k]
    return [(float(s),c) for s,c in ranked]
