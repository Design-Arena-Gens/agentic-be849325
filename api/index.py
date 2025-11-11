import os
from typing import Any, Dict, List, Optional

import httpx
from fastapi import FastAPI, HTTPException, Query


app = FastAPI(title="YouTube Comment API", version="1.0.0")


YOUTUBE_API_URL = "https://www.googleapis.com/youtube/v3/commentThreads"


def extract_video_id(url: str) -> str:
    """Best effort extraction of video id from a YouTube url or id."""
    if not url:
        raise ValueError("Missing video id or url")

    trimmed = url.strip()
    if not trimmed:
        raise ValueError("Missing video id or url")

    # Short-circuit when a video id is provided directly
    if len(trimmed) == 11 and all(c.isalnum() or c in "-_" for c in trimmed):
        return trimmed

    lowercase = trimmed.lower()
    if "youtu.be" in lowercase:
        return trimmed.rstrip("/").split("/")[-1]

    if "youtube.com" in lowercase:
        return _extract_from_query(trimmed)

    # Fall back to last path segment for unknown hosts
    return trimmed.rstrip("/").split("/")[-1]


def _extract_from_query(url: str) -> str:
    from urllib.parse import parse_qs, urlparse

    parsed = urlparse(url)
    query = parse_qs(parsed.query)
    candidates = query.get("v") or []
    if candidates:
        return candidates[0]

    if parsed.path:
        segments = [segment for segment in parsed.path.split("/") if segment]
        if segments:
            return segments[-1]

    raise ValueError("Unable to determine video id from url")


async def fetch_comments(video_id: str, max_results: int = 100, page_token: Optional[str] = None) -> Dict[str, Any]:
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="YOUTUBE_API_KEY is not configured")

    params: Dict[str, Any] = {
        "part": "snippet",
        "videoId": video_id,
        "maxResults": max(1, min(max_results, 100)),
        "textFormat": "plainText",
        "order": "relevance",
        "key": api_key,
    }
    if page_token:
        params["pageToken"] = page_token

    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, read=30.0)) as client:
        response = await client.get(YOUTUBE_API_URL, params=params)

    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.json())

    payload = response.json()
    comments: List[Dict[str, Any]] = []
    for item in payload.get("items", []):
        snippet = item.get("snippet", {})
        top_level = snippet.get("topLevelComment", {}).get("snippet", {})
        if not top_level:
            continue
        comment = {
            "author": top_level.get("authorDisplayName"),
            "author_channel_url": top_level.get("authorChannelUrl"),
            "text": top_level.get("textDisplay"),
            "like_count": top_level.get("likeCount", 0),
            "published_at": top_level.get("publishedAt"),
            "updated_at": top_level.get("updatedAt"),
            "reply_count": snippet.get("totalReplyCount", 0),
        }
        comments.append(comment)

    return {
        "video_id": video_id,
        "comments": comments,
        "next_page_token": payload.get("nextPageToken"),
    }


@app.get("/comments")
async def get_comments(url: str = Query(..., description="YouTube video url or id"), max_results: int = Query(25, le=100, ge=1), page_token: Optional[str] = Query(None)) -> Dict[str, Any]:
    try:
        video_id = extract_video_id(url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return await fetch_comments(video_id, max_results=max_results, page_token=page_token)


@app.get("/")
def health() -> Dict[str, str]:
    return {"status": "ok"}
