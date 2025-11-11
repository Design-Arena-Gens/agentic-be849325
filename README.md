# YouTube Comment API

Python FastAPI service that exposes YouTube video comments through a simple REST API. Supply a YouTube video URL or id and receive structured comment data pulled from the YouTube Data API.

## Requirements

- Python 3.11+
- A valid `YOUTUBE_API_KEY` environment variable (YouTube Data API v3 key)

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running Locally

```bash
export YOUTUBE_API_KEY=YOUR_KEY
uvicorn api.index:app --reload
```

Open `http://127.0.0.1:8000/docs` for interactive API docs.

## Endpoints

- `GET /comments?url=<video>`: Fetch top-level comments. Query params:
  - `url`: YouTube URL or video id (required)
  - `max_results`: 1-100 (default 25)
  - `page_token`: Use to paginate with the YouTube API `nextPageToken`
- `GET /`: Health check

## Testing

```bash
pytest
```

## Deployment

Packaged for Vercel Python serverless functions. After configuration run:

```bash
vercel deploy --prod --yes --token $VERCEL_TOKEN --name agentic-be849325
```
