from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from sentence_transformers import SentenceTransformer
import chromadb
from datetime import datetime

# -------------------- INIT --------------------

app = FastAPI(
    title="🚀 Regulatory Compliance RAG System",
    version="1.0.0"
)

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

chroma_client = chromadb.PersistentClient(path="./chromadb")
collection = chroma_client.get_or_create_collection(
    name="compliance_docs",
    metadata={"hnsw:space": "cosine"}
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- MODELS --------------------

class Question(BaseModel):
    text: str
    regulation: Optional[str] = None

class Answer(BaseModel):
    answer: str
    citations: List[dict]
    confidence: str
    jurisdiction: str
    timestamp: str

class IngestionRequest(BaseModel):
    regulation: str
    content: str
    article: str = "N/A"
    section: str = "N/A"
    jurisdiction: str = "Multi"

# -------------------- HELPERS --------------------

def detect_regulation(text: str) -> Optional[str]:
    text = text.lower()
    if "gdpr" in text:
        return "GDPR"
    if "hipaa" in text:
        return "HIPAA"
    if "sox" in text:
        return "SOX"
    return None


def get_embedding(text: str) -> List[float]:
    return embedding_model.encode(text).tolist()


def chunk_text(text: str, chunk_size: int = 300, overlap: int = 60) -> List[str]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if len(chunk) > 50:
            chunks.append(chunk.strip())
    return chunks

# -------------------- SAMPLE DATA --------------------

SAMPLE_DOCS = {
    "GDPR": {
        "content": """Article 15 – Right of access by the data subject.
The data subject shall have the right to obtain confirmation as to whether personal data is being processed.""",
        "jurisdiction": "EU",
        "article": "15"
    },
    "HIPAA": {
        "content": """HIPAA §164.400 – Breach Notification Rule.
A covered entity must notify affected individuals following a breach.""",
        "jurisdiction": "US",
        "article": "164.400"
    },
    "SOX": {
        "content": """SOX Section 404 – Management Assessment of Internal Controls.""",
        "jurisdiction": "US",
        "article": "404"
    }
}

# -------------------- STARTUP: PRELOAD --------------------

@app.on_event("startup")
def preload_documents():
    # if collection.count() > 0:
    #     return

    for regulation, data in SAMPLE_DOCS.items():
        chunks = chunk_text(data["content"])

        for i, chunk in enumerate(chunks):
            collection.add(
                ids=[f"{regulation}_{i}"],
                documents=[chunk],
                embeddings=[get_embedding(chunk)],
                metadatas=[{
                    "regulation": regulation,
                    "article": data["article"],
                    "section": str(i + 1),
                    "jurisdiction": data["jurisdiction"],
                    "source": regulation
                }]
            )

# -------------------- INGEST --------------------

@app.post("/ingest")
def ingest_document(req: IngestionRequest):
    chunks = chunk_text(req.content)

    if not chunks:
        raise HTTPException(status_code=400, detail="Content too short")

    for i, chunk in enumerate(chunks):
        collection.add(
            ids=[f"{req.regulation}_{req.article}_{i}"],
            documents=[chunk],
            embeddings=[get_embedding(chunk)],
            metadatas=[{
                "regulation": req.regulation,
                "article": req.article,
                "section": req.section,
                "jurisdiction": req.jurisdiction,
                "source": req.regulation
            }]
        )

    return {"status": "success", "chunks_added": len(chunks)}

# -------------------- ASK --------------------

@app.post("/ask", response_model=Answer)
def ask(question: Question):

    regulation = question.regulation or detect_regulation(question.text)

    if not regulation:
        return Answer(
            answer="Unable to determine the regulation from the question.",
            citations=[],
            confidence="Low",
            jurisdiction="N/A",
            timestamp=datetime.now().isoformat()
        )

    query_embedding = get_embedding(question.text)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3,
        where={"regulation": regulation},
        include=["documents", "metadatas", "distances"]
    )

    docs = results["documents"][0]
    metas = results["metadatas"][0]

    if not docs:
        return Answer(
            answer=f"No authoritative source found for {regulation}.",
            citations=[],
            confidence="Low",
            jurisdiction="N/A",
            timestamp=datetime.now().isoformat()
        )

    answer_text = f"Based on {regulation} regulatory sources:\n\n"
    citations = []

    for doc, meta in zip(docs, metas):
        if meta["regulation"] != regulation:
            continue

        answer_text += f"- {doc}\n\n"

        citations.append({
            "regulation": meta["regulation"],
            "article": meta["article"],
            "section": meta["section"],
            "jurisdiction": meta["jurisdiction"],
            "snippet": doc[:150] + "..."
        })

    return Answer(
        answer=answer_text.strip(),
        citations=citations,
        confidence="High",
        jurisdiction=metas[0]["jurisdiction"],
        timestamp=datetime.now().isoformat()
    )

# -------------------- ROOT --------------------

@app.get("/")
def root():
    return {
        "status": "✅ LIVE",
        "docs": "http://127.0.0.1:8000/docs",
        "endpoints": ["/ask", "/ingest"],
        "collection_size": collection.count()
    }

# -------------------- RUN --------------------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
