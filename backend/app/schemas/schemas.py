from pydantic import BaseModel
import uuid
from datetime import datetime
from typing import List, Optional
from app.models.models import RecordingStatus

class UserBase(BaseModel):
    email: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None

class UserCreate(UserBase):
    google_id: str

class User(UserBase):
    id: uuid.UUID

    class Config:
        orm_mode = True

class RecordingBase(BaseModel):
    status: RecordingStatus

class RecordingCreate(BaseModel):
    user_id: uuid.UUID

class Recording(RecordingBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    audio_file_path: Optional[str] = None
    transcription_text: Optional[str] = None
    llm_provider: Optional[str] = None

    class Config:
        orm_mode = True

class RecordingChunkBase(BaseModel):
    chunk_index: int
    duration_seconds: Optional[int] = None

class RecordingChunkCreate(RecordingChunkBase):
    recording_id: uuid.UUID
    audio_blob_path: str

class RecordingChunk(RecordingChunkBase):
    id: uuid.UUID
    recording_id: uuid.UUID
    uploaded_at: datetime
    audio_blob_path: str

    class Config:
        orm_mode = True
