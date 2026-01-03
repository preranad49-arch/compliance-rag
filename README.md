# 📘 Regulatory Compliance RAG System

A **Retrieval-Augmented Generation (RAG)** based Question & Answer system for regulatory compliance domains such as **GDPR, HIPAA, and SOX**.  
This project uses **FastAPI**, **ChromaDB**, and **local sentence-transformer embeddings** (no paid API required).

---

## 📂 Project Structure

```text
compliance-rag/
├── main.py              # FastAPI backend (Q&A + ingestion)
├── index.html           # Simple frontend UI
├── .env                 # Environment variables (API key if needed)
├── requirements.txt     # Python dependencies
├── ingest_sample.py     # Script to ingest sample GDPR data
└── README.md            # Project documentation

## 🚀 Features

📚 Regulatory document ingestion (GDPR, HIPAA, SOX)

🔍 Semantic search using ChromaDB

🧠 Local embeddings using SentenceTransformers

❌ No OpenAI quota dependency

⚡ FastAPI backend with Swagger UI

🌐 Simple frontend for asking questions

📑 Answer citations with confidence level

🛠️ Tech Stack

Backend: FastAPI, Uvicorn

Vector DB: ChromaDB (persistent storage)

Embeddings: all-MiniLM-L6-v2 (SentenceTransformers)

Frontend: HTML + Fetch API

Language: Python 3.11

📦 Installation
1️⃣ Clone the project
git clone https://github.com/preranad49-arch/compliance-rag.git
cd compliance-rag

2️⃣ Create virtual environment (recommended)
python -m venv venv

3️⃣ Install dependencies
pip install -r requirements.txt

⚙️ Environment Setup

Create a .env file (optional if not using OpenAI):

OPENAI_API_KEY=sk-xxxxxxxx


⚠️ This project does not require OpenAI by default.
Local embeddings are used.

▶️ Running the Application

Start the backend server:

uvicorn main:app --reload --host 127.0.0.1 --port 8001


Server will run at:

http://127.0.0.1:8001

📖 API Documentation (Swagger)

Open in browser:

http://127.0.0.1:8001/docs

🧪 Testing the Q&A Endpoint
Example Request
POST /ask
{
  "text": "What is GDPR Article 15?"
}

Example Response
{
  "answer": "...",
  "citations": [...],
  "confidence": "High",
  "jurisdiction": "EU",
  "timestamp": "2026-01-02T14:27:10"
}

📥 Ingest Sample Data

Run the ingestion script:

python ingest_sample.py


This will ingest:

GDPR Article 15

HIPAA §164.400

SOX Section 404

🧠 How It Works (Architecture)

Regulatory documents are chunked

Each chunk is embedded locally

Embeddings stored in ChromaDB

User query is embedded

Top relevant chunks retrieved

Answer generated strictly from sources

Citations and confidence returned

🔒 Compliance & Safety

Answers are source-bound

No hallucinations

Includes confidence level

Informational only (not legal advice)

🎯 Use Cases

Compliance teams

Regulatory audits

Internal policy Q&A

Academic projects

RAG system demonstrations

📌 Future Enhancements

PDF ingestion

Role-based access

UI improvements

More regulations (PCI-DSS, ISO, RBI)

Answer summarization

👩‍💻 Author

Prerana Das
