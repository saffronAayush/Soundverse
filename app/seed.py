from sqlalchemy.orm import Session

from app.models import Clip


SEED_CLIPS = [
    {
        "title": "Calm Dawn",
        "description": "Soft ambient texture for a peaceful start.",
        "genre": "ambient",
        "duration": "30s",
        "audio_url": "https://cdn.pixabay.com/download/audio/2022/03/15/audio_c8c8a73467.mp3?filename=calm-meditation-112191.mp3",
    },
    {
        "title": "Neon Pulse",
        "description": "Short electronic groove with bright synths.",
        "genre": "electronic",
        "duration": "28s",
        "audio_url": "https://cdn.pixabay.com/download/audio/2022/08/02/audio_884fe92f4f.mp3?filename=electronic-future-beats-117997.mp3",
    },
    {
        "title": "City Pop Snap",
        "description": "Pop-inspired upbeat loop for quick previews.",
        "genre": "pop",
        "duration": "32s",
        "audio_url": "https://cdn.pixabay.com/download/audio/2022/10/30/audio_0f7a1f4f2a.mp3?filename=future-pop-126266.mp3",
    },
    {
        "title": "Lo-Fi Break",
        "description": "Chill lo-fi sample with warm tape feel.",
        "genre": "lofi",
        "duration": "30s",
        "audio_url": "https://cdn.pixabay.com/download/audio/2022/05/16/audio_7ab31de6fd.mp3?filename=lofi-study-112191.mp3",
    },
    {
        "title": "Deep Tension",
        "description": "Minimal cinematic hit with suspense energy.",
        "genre": "cinematic",
        "duration": "27s",
        "audio_url": "https://cdn.pixabay.com/download/audio/2022/03/10/audio_fa5f6f43aa.mp3?filename=dark-piano-ambient-111997.mp3",
    },
    {
        "title": "Summer Bounce",
        "description": "Bright rhythmic groove with playful percussion.",
        "genre": "dance",
        "duration": "29s",
        "audio_url": "https://cdn.pixabay.com/download/audio/2022/03/14/audio_5cb43e6c35.mp3?filename=house-party-112194.mp3",
    },
]


def seed_clips_if_empty(db: Session) -> None:
    existing = db.query(Clip).count()
    if existing > 0:
        return

    for clip_data in SEED_CLIPS:
        db.add(Clip(**clip_data))
    db.commit()
