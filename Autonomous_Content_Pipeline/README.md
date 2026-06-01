# Content Pipeline

Simple Groq-powered multi-agent blog content generator.

## Files

```
├── backend/
│   ├── app/
│   │   ├── config.py     Settings (3 env vars)
│   │   ├── database.py   PostgreSQL table + session
│   │   ├── agents.py     Groq agent + DuckDuckGo search
│   │   ├── pipeline.py   6-step workflow
│   │   └── main.py       FastAPI endpoints
│   └── requirements.txt
├── frontend/
│   ├── app.py            Streamlit UI
│   └── requirements.txt
└── backend/.env.example
```

## Setup

1. Install dependencies:
   pip install -r backend/requirements.txt
   pip install -r frontend/requirements.txt

2. Create your .env file:
   cp backend/.env.example backend/.env
   # Add your GROQ_API_KEY and DATABASE_URL

3. Run backend (Terminal 1):
   uvicorn backend.app.main:app --reload --port 8000

4. Run frontend (Terminal 2):
   streamlit run frontend/app.py

## API Keys needed

| Service    | Required | Free? | Link                        |
|------------|----------|-------|-----------------------------|
| Groq       | Yes      | Yes   | console.groq.com            |
| PostgreSQL | Yes      | Yes   | local Docker or neon.tech   |
| DuckDuckGo | No       | Yes   | built-in, no key needed     |
