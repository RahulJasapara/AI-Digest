# AI Digest

AI Digest is a research paper retrieval, summarization, and validation system. It uses semantic search to find relevant papers, generates summaries using local LLMs (Ollama), and optionally validates summaries using NotebookLM automation.

## Features

- **Semantic Search**: Search research papers using ArXiv and Semantic Scholar APIs
- **Intelligent Ranking**: k-NN similarity ranking using OpenAI embeddings
- **Multi-level Summarization**: Short, detailed, and query-focused summaries
- **Local LLM Integration**: Uses Ollama for local summarization (no API costs)
- **NotebookLM Validation**: Optional validation and refinement using NotebookLM
- **Modern UI**: React-based frontend with clean, responsive design

## Architecture

```
Query → Retrieval → Ranking → Summarization → NotebookLM → Output
```

### Components

- **Backend**: FastAPI with PostgreSQL
- **Frontend**: React with React Router
- **Automation**: Playwright scripts for NotebookLM interaction

## Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 15+
- Ollama (for local LLM)
- OpenAI API key (for embeddings)
- Playwright (for NotebookLM automation)

## Setup

### 1. Clone and Install Dependencies

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install

# Playwright
cd ../playwright
npm install playwright
npx playwright install
```

### 2. Database Setup

Start PostgreSQL using Docker Compose:

```bash
docker-compose up -d postgres
```

Or use your own PostgreSQL instance and update `DATABASE_URL` in `.env`.

### 3. Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Required variables:
- `OPENAI_API_KEY`: Your OpenAI API key for embeddings
- `DATABASE_URL`: PostgreSQL connection string
- `OLLAMA_BASE_URL`: Ollama server URL (default: http://localhost:11434)
- `OLLAMA_MODEL`: Model name (default: llama3)

### 4. Initialize Database

```bash
cd backend
python -c "from app.database import engine, Base; from app.models import Paper, Summary; Base.metadata.create_all(bind=engine)"
```

### 5. Start Ollama

Make sure Ollama is running and has the model you specified:

```bash
ollama serve
ollama pull llama3  # or your preferred model
```

## Running

### Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

API docs will be available at http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm start
```

Frontend will be available at http://localhost:3000

## API Endpoints

### Search Papers
```
GET /api/v1/search?query={query}&limit={n}
```

### Summarize Paper
```
POST /api/v1/summarize
Body: { "paper_id": 1 } or { "text": "..." }
```

### Ingest Papers
```
POST /api/v1/ingest/url
POST /api/v1/ingest/arxiv/{arxiv_id}
POST /api/v1/ingest/pdf
```

## Project Structure

```
aidigest/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # Database setup
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── routers/             # API routes
│   │   ├── services/            # Business logic
│   │   ├── models/              # SQLAlchemy models
│   │   └── utils/               # Utilities
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   └── utils/               # API client
│   └── package.json
├── playwright/
│   ├── notebooklm_automation.js # NotebookLM automation
│   └── scraper.js               # Fallback scraper
├── docker-compose.yml
├── .env.example
└── README.md
```

## Development

### Backend Development

- Use `uvicorn app.main:app --reload` for auto-reload
- Check API docs at `/docs` endpoint
- Database migrations: Update models and recreate tables

### Frontend Development

- React app with hot reload
- API URL configured via `REACT_APP_API_URL` env var
- Components are modular and reusable

### NotebookLM Automation

The Playwright scripts automate NotebookLM interaction. Note that:
- NotebookLM UI may change, requiring selector updates
- Scripts run in non-headless mode by default for debugging
- Timeout is set to 5 minutes for long operations

## Troubleshooting

### Database Connection Issues
- Check PostgreSQL is running: `docker-compose ps`
- Verify `DATABASE_URL` in `.env`
- Ensure database exists: `createdb aidigest`

### Ollama Connection Issues
- Verify Ollama is running: `curl http://localhost:11434/api/tags`
- Check model is installed: `ollama list`
- Update `OLLAMA_BASE_URL` if using remote instance

### Embedding Issues
- Verify `OPENAI_API_KEY` is set correctly
- Check API quota and rate limits
- Try a different embedding model

### NotebookLM Automation Issues
- Update selectors in `notebooklm_automation.js` if UI changed
- Run in non-headless mode to debug
- Check browser console for errors

## License

MIT

