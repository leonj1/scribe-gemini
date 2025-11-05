from sqlalchemy import Column, String, DateTime, func, ForeignKey, Enum as SQLAlchemyEnum, Text, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.types import TypeDecorator, CHAR
from app.db.database import Base
import enum
import uuid

class UUIDType(TypeDecorator):
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        else:
            return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            return uuid.UUID(value)

class User(Base):
    __tablename__ = "users"

    id = Column(UUIDType, primary_key=True, default=uuid.uuid4)
    google_id = Column(String(255), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    display_name = Column(String(255))
    avatar_url = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    recordings = relationship("Recording", back_populates="user")

class RecordingStatus(enum.Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    ENDED = "ended"

class Recording(Base):
    __tablename__ = "recordings"

    id = Column(UUIDType, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUIDType, ForeignKey("users.id"), nullable=False)
    status = Column(SQLAlchemyEnum(RecordingStatus), default=RecordingStatus.ACTIVE)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    audio_file_path = Column(String(255))
    transcription_text = Column(Text)
    llm_provider = Column(String(255), default="requestyai")

    user = relationship("User", back_populates="recordings")
    chunks = relationship("RecordingChunk", back_populates="recording")

class RecordingChunk(Base):
    __tablename__ = "recording_chunks"

    id = Column(UUIDType, primary_key=True, default=uuid.uuid4)
    recording_id = Column(UUIDType, ForeignKey("recordings.id"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    audio_blob_path = Column(String(255), nullable=False)
    duration_seconds = Column(Integer)
    uploaded_at = Column(DateTime, server_default=func.now())

    recording = relationship("Recording", back_populates="chunks")
