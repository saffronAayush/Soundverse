from contextlib import asynccontextmanager
from time import time
from uuid import uuid4

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from prometheus_fastapi_instrumentator import Instrumentator
from sqlalchemy.orm import Session
from prometheus_client import Counter

from app.config import settings
from app.database import Base, SessionLocal, engine, get_db
from app.models import Clip
from app.schemas import ClipCreate, ClipOut, ClipStats
from app.seed import seed_clips_if_empty

@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_clips_if_empty(db)
    finally:
        db.close()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
RECENT_STREAMS: dict[tuple[int, str, str], float] = {}
RECENT_FALLBACK: dict[tuple[int, str, str], float] = {}
PLAY_DEBOUNCE_SECONDS = 10.0

allowed_origins = [origin.strip() for origin in settings.cors_origins.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
Instrumentator().instrument(app).expose(app, include_in_schema=False)

CLIP_PLAYS = Counter(
    "clip_plays_total",
    "Total number of clip plays",
    ["clip_id"]
)

@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}


@app.get("/play", response_model=list[ClipOut])
def list_clips(db: Session = Depends(get_db)):
    return db.query(Clip).order_by(Clip.id).all()


@app.get("/play/{clip_id}/stream")
async def stream_clip(clip_id: int, request: Request, db: Session = Depends(get_db)):
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")

    # Browsers/audio players often make multiple requests for one playback
    # (e.g., range requests/chunk probes). Count only the initial fetch.
    range_header = request.headers.get("range", "")
    should_count_this_request = (range_header == "") or range_header.startswith("bytes=0-")

    # Debounce duplicate initial requests by clip + stable session cookie.
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")
    session_id = request.cookies.get("play_session_id")
    generated_session = False
    if not session_id:
        session_id = str(uuid4())
        generated_session = True

    key = (clip.id, session_id, "session")
    now = time()
    last_seen = RECENT_STREAMS.get(key)
    should_increment = should_count_this_request and (
        last_seen is None or (now - last_seen) > PLAY_DEBOUNCE_SECONDS
    )

    # Fallback guard for very first concurrent requests before cookie is persisted by browser.
    if should_increment and generated_session:
        fallback_key = (clip.id, client_ip, user_agent)
        fallback_last_seen = RECENT_FALLBACK.get(fallback_key)
        if fallback_last_seen is not None and (now - fallback_last_seen) <= PLAY_DEBOUNCE_SECONDS:
            should_increment = False
        else:
            RECENT_FALLBACK[fallback_key] = now

    if should_increment:
        clip.play_count += 1
        db.commit()
        db.refresh(clip)
        RECENT_STREAMS[key] = now
        
        # Prometheus metric
        CLIP_PLAYS.labels(clip_id=str(clip.id)).inc()

    try:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            response = await client.get(str(clip.audio_url))
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Unable to fetch audio: {exc}") from exc

    headers = {"Content-Disposition": f'inline; filename="clip-{clip.id}.mp3"'}
    stream_response = StreamingResponse(
        iter([response.content]),
        media_type="audio/mpeg",
        headers=headers,
    )
    stream_response.set_cookie(
        key="play_session_id",
        value=session_id,
        max_age=60 * 60 * 24 * 30,
        httponly=True,
        samesite="lax",
    )
    return stream_response


@app.get("/play/{clip_id}/stats", response_model=ClipStats)
def clip_stats(clip_id: int, db: Session = Depends(get_db)):
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")
    return clip


@app.post("/play", response_model=ClipOut, status_code=201)
def create_clip(payload: ClipCreate, db: Session = Depends(get_db)):
    clip = Clip(
        title=payload.title,
        description=payload.description,
        genre=payload.genre,
        duration=payload.duration,
        audio_url=str(payload.audio_url),
    )
    db.add(clip)
    db.commit()
    db.refresh(clip)
    return clip
