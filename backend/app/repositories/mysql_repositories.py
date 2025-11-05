from typing import List
from sqlalchemy.orm import Session
from app.models import models
from app.repositories.interfaces import RecordingRepository, UserRepository
import uuid

class MySQLRecordingRepository(RecordingRepository):
    def __init__(self, db: Session):
        self.db = db

    def create_recording(self, user_id: uuid.UUID) -> models.Recording:
        db_recording = models.Recording(user_id=user_id)
        self.db.add(db_recording)
        self.db.commit()
        self.db.refresh(db_recording)
        return db_recording

    def get_recording(self, recording_id: uuid.UUID) -> models.Recording:
        return self.db.query(models.Recording).filter(models.Recording.id == recording_id).first()

    def list_recordings(self, user_id: uuid.UUID) -> List[models.Recording]:
        return self.db.query(models.Recording).filter(models.Recording.user_id == user_id).all()

    def add_chunk(self, recording_id: uuid.UUID, chunk_path: str, index: int) -> None:
        db_chunk = models.RecordingChunk(
            recording_id=recording_id,
            audio_blob_path=chunk_path,
            chunk_index=index
        )
        self.db.add(db_chunk)
        self.db.commit()

    def mark_paused(self, recording_id: uuid.UUID) -> None:
        db_recording = self.get_recording(recording_id)
        db_recording.status = models.RecordingStatus.PAUSED
        self.db.commit()

    def mark_ended(self, recording_id: uuid.UUID, full_audio_path: str, transcription: str) -> None:
        db_recording = self.get_recording(recording_id)
        db_recording.status = models.RecordingStatus.ENDED
        db_recording.audio_file_path = full_audio_path
        db_recording.transcription_text = transcription
        self.db.commit()

class MySQLUserRepository(UserRepository):
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_google_id(self, google_id: str) -> models.User:
        return self.db.query(models.User).filter(models.User.google_id == google_id).first()

    def get_user_by_id(self, user_id: uuid.UUID) -> models.User:
        return self.db.query(models.User).filter(models.User.id == user_id).first()

    def create_user(self, google_id: str, email: str, display_name: str, avatar_url: str) -> models.User:
        db_user = models.User(
            google_id=google_id,
            email=email,
            display_name=display_name,
            avatar_url=avatar_url
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user
