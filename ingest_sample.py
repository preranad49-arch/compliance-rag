# ingest_sample.py (run once)
import requests
import json

# Ingest GDPR sample via your /ingest endpoint
response = requests.post(
    "http://localhost:8000/ingest",
    json={
        "regulation": "GDPR",
        "content": "Article 15 - Right of access... [your sample text]",
        "article": "Article 15",
        "section": "1",
        "jurisdiction": "EU"
    }
)
print(response.json())
