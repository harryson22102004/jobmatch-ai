# JobMatch AI

Explainable job-discovery and ranking API built with FastAPI. A candidate profile is matched against a local job catalogue using transparent lexical similarity, skill overlap, and location preferences.

## Implemented

- FastAPI endpoints to add/list jobs and rank jobs for a candidate.
- SQLite by default; PostgreSQL support through `DATABASE_URL`.
- TF-IDF + cosine similarity baseline retrieval.
- Skill-overlap and location scoring with explicit, configurable weights.
- Filters for remote-only roles, minimum salary, and excluded keywords.
- Ranking metrics: Precision@K, Recall@K, and NDCG@K.
- Sample data, tests, Dockerfile, and Docker Compose.

**Scope note:** this version does not scrape job boards, parse uploaded resumes, call external LLMs, or use vector embeddings. Sample jobs are synthetic and labelled as such. These are future extensions, not current capabilities.

## Quick start

Python 3.10+.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.seed_data
uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Example request

POST `/match`:

```json
{
  "skills": ["python", "sql", "fastapi"],
  "summary": "Computer science student interested in backend engineering.",
  "preferred_locations": ["Bengaluru", "Remote"],
  "remote_only": false,
  "minimum_salary": 500000,
  "excluded_keywords": ["unpaid"],
  "top_k": 5
}
```

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/jobs` | List jobs |
| POST | `/jobs` | Add a job |
| POST | `/match` | Filter and rank jobs |

## Configuration

Copy `.env.example` to `.env`. Set `DATABASE_URL` to use another database. Docker Compose starts PostgreSQL and points the API at it.

## Evaluation

`app/metrics.py` implements Precision@K, Recall@K and NDCG@K. Add a human-labelled relevance dataset before publishing benchmark results. No ranking benchmark is claimed yet.

## Architecture

```text
Candidate profile -> preference filters -> job catalogue
                                      |
                                      v
                         TF-IDF lexical retrieval
                                      |
                                      v
                           skills/location scores
                                      |
                                      v
                          ranked results + reasons
```

## Roadmap

- Resume text extraction with file validation and size limits.
- Sentence Transformers embeddings and vector search.
- Permitted job-feed ingestion and deduplication.
- Labelled ranking evaluation and experiment comparison.
- Authentication, rate limiting, and persisted candidate preferences.

## Tests

```bash
pytest -q
```

## License

MIT
