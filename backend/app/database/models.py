"""
app/database/models.py
------------------------------------------------------------------------------
SQLAlchemy models + engine/session setup. Defaults to a local SQLite file so
the project runs with zero external setup; set DATABASE_URL (see config.py)
to point at Postgres or MySQL instead.
"""

import uuid
import datetime as dt

from sqlalchemy import create_engine, Column, String, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session

from app.config import settings

Base = declarative_base()

_engine_kwargs = {"pool_pre_ping": True}
if settings.DATABASE_URL.startswith("sqlite"):
    _engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(settings.DATABASE_URL, **_engine_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def new_id() -> str:
    return str(uuid.uuid4())


class HCP(Base):
    __tablename__ = "hcps"
    id = Column(String, primary_key=True, default=new_id)
    name = Column(String, nullable=False)
    specialty = Column(String)
    hospital = Column(String)


class Interaction(Base):
    __tablename__ = "interactions"
    id = Column(String, primary_key=True, default=new_id)
    hcp_id = Column(String, ForeignKey("hcps.id"), nullable=True)
    hcp_name_raw = Column(String)                 # name as mentioned/typed, pre-resolution
    interaction_type = Column(String, default="Visit")
    occurred_at = Column(DateTime, default=dt.datetime.utcnow)
    products_discussed = Column(String, default="")
    samples_provided = Column(String, default="")
    sentiment = Column(String, default="Neutral")
    notes = Column(Text, default="")
    follow_up_needed = Column(Boolean, default=False)
    source = Column(String, default="form")       # form | chat
    created_at = Column(DateTime, default=dt.datetime.utcnow)
    edited_at = Column(DateTime, nullable=True)
    edit_history = Column(Text, nullable=True)    # JSON list of prior versions


class FollowUp(Base):
    __tablename__ = "follow_ups"
    id = Column(String, primary_key=True, default=new_id)
    interaction_id = Column(String, ForeignKey("interactions.id"))
    due_date = Column(DateTime)
    note = Column(Text)
    done = Column(Boolean, default=False)


def init_db():
    """Creates tables and seeds sample HCPs on first run."""
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        if db.query(HCP).count() == 0:
            db.add_all([
                HCP(id="hcp_1", name="Dr. Ananya Rao", specialty="Cardiology", hospital="Apollo Hospitals"),
                HCP(id="hcp_2", name="Dr. Vikram Sen", specialty="Endocrinology", hospital="Fortis Healthcare"),
                HCP(id="hcp_3", name="Dr. Meera Iyer", specialty="Oncology", hospital="Max Super Speciality"),
            ])
            db.commit()
            print("[startup] Seeded 3 sample HCPs.")
    finally:
        db.close()


def get_db():
    """FastAPI dependency yielding a scoped session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()