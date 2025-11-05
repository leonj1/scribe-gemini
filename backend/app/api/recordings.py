from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.repositories.mysql_repositories import MySQLRecordingRepository, MySQLUserRepository
from app.schemas.schemas import Recording, User
from app import models
from typing import List
import uuid
from app.core.config import settings
import os
import shutil
from app.llm.requestyai_provider import RequestYaiProvider
from fastapi.security import OAuth2PasswordBearer
import jwt

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    
    user_repo = MySQLUserRepository(db)
    user = user_repo.get_user_by_id(uuid.UUID(user_id))
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.post("/", response_model=Recording)
def create_recording(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo = MySQLRecordingRepository(db)
    recording = repo.create_recording(user_id=user.id)
    return recording

@router.get("/", response_model=List[Recording])
def list_recordings(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo = MySQLRecordingRepository(db)
    recordings = repo.list_recordings(user_id=user.id)
    return recordings

@router.post("/{recording_id}/chunks")
async def upload_chunk(
    recording_id: uuid.UUID,
    chunk_index: int = Form(...),
    audio_chunk: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo = MySQLRecordingRepository(db)
    recording = repo.get_recording(recording_id)
    if not recording or recording.user_id != user.id:
        raise HTTPException(status_code=404, detail="Recording not found")

    storage_path = os.path.join(settings.AUDIO_STORAGE_PATH, str(recording_id))
    os.makedirs(storage_path, exist_ok=True)
    
    chunk_path = os.path.join(storage_path, f"chunk_{chunk_index}.webm")
    with open(chunk_path, "wb") as buffer:
        shutil.copyfileobj(audio_chunk.file, buffer)

    repo.add_chunk(recording_id, chunk_path, chunk_index)
    return {"message": "Chunk uploaded successfully"}

@router.patch("/{recording_id}/pause")
def pause_recording(
    recording_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo = MySQLRecordingRepository(db)
    recording = repo.get_recording(recording_id)
    if not recording or recording.user_id != user.id:
        raise HTTPException(status_code=404, detail="Recording not found")

    repo.mark_paused(recording_id)
    return {"message": "Recording paused"}

@router.post("/{recording_id}/finish")
def finish_recording(
    recording_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo = MySQLRecordingRepository(db)
    recording = repo.get_recording(recording_id)
    if not recording or recording.user_id != user.id:
        raise HTTPException(status_code=404, detail="Recording not found")

    # Assemble chunks
    storage_path = os.path.join(settings.AUDIO_STORAGE_PATH, str(recording_id))
    full_audio_path = os.path.join(storage_path, "full_audio.webm")
    
    chunks = sorted(os.listdir(storage_path))
    with open(full_audio_path, "wb") as outfile:
        for chunk_filename in chunks:
            if chunk_filename.startswith("chunk_"):
                with open(os.path.join(storage_path, chunk_filename), "rb") as infile:
                    outfile.write(infile.read())

    # Transcribe
    llm_provider = RequestYaiProvider()
    transcription = llm_provider.transcribe_audio(full_audio_path)

    repo.mark_ended(recording_id, full_audio_path, transcription)
    return {"message": "Recording finished and transcription started"}

@router.get("/{recording_id}", response_model=Recording)
def get_recording(
    recording_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo = MySQLRecordingRepository(db)
    recording = repo.get_recording(recording_id)
    if not recording or recording.user_id != user.id:
        raise HTTPException(status_code=404, detail="Recording not found")
    return recording
