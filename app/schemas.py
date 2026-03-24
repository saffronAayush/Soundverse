from pydantic import BaseModel, HttpUrl


class ClipBase(BaseModel):
    title: str
    description: str
    genre: str
    duration: str
    audio_url: HttpUrl


class ClipCreate(ClipBase):
    pass


class ClipOut(ClipBase):
    id: int
    play_count: int

    class Config:
        from_attributes = True


class ClipStats(BaseModel):
    id: int
    title: str
    genre: str
    duration: str
    play_count: int

    class Config:
        from_attributes = True
