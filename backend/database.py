"""SQLAlchemy database models and operations for the Speaking Improvement App."""

import os
from datetime import datetime, timedelta
import random

from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.sql import func

from config import DATABASE_PATH

# For production, we can use an environment variable DATABASE_URL
# e.g., postgresql://user:password@host/dbname
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{DATABASE_PATH}")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class SessionModel(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, nullable=False)
    duration_seconds = Column(Float)
    audio_filename = Column(String)
    transcription = Column(String)
    filler_count = Column(Integer, default=0)
    wpm = Column(Float, default=0)
    vocabulary_score = Column(Float, default=0)
    notes = Column(String)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

class FillerDetailModel(Base):
    __tablename__ = "filler_details"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    filler_word = Column(String, nullable=False)
    count = Column(Integer, default=0)

class PathwaysProgressModel(Base):
    __tablename__ = "pathways_progress"
    id = Column(Integer, primary_key=True, index=True)
    path_name = Column(String, nullable=False)
    project_number = Column(Integer, nullable=False)
    project_name = Column(String, nullable=False)
    completed = Column(Integer, default=0)
    completed_date = Column(String)

class SpeechOutlineModel(Base):
    __tablename__ = "speech_outlines"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    opening = Column(String, default="")
    point1 = Column(String, default="")
    point2 = Column(String, default="")
    point3 = Column(String, default="")
    conclusion = Column(String, default="")
    cta = Column(String, default="")
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

def init_db():
    """Initialize the database schema."""
    Base.metadata.create_all(bind=engine)

def to_dict(obj):
    if not obj:
        return None
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}

# --- Session CRUD ---

def create_session(date, duration_seconds, audio_filename, transcription,
                   filler_count, wpm, vocabulary_score, notes=""):
    """Insert a new speech session and return its id."""
    db = SessionLocal()
    new_session = SessionModel(
        date=date, duration_seconds=duration_seconds, audio_filename=audio_filename,
        transcription=transcription, filler_count=filler_count, wpm=wpm,
        vocabulary_score=vocabulary_score, notes=notes
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    sid = new_session.id
    db.close()
    return sid

def insert_filler_details(session_id, filler_dict):
    """Insert filler word breakdown for a session."""
    db = SessionLocal()
    for word, count in filler_dict.items():
        if count > 0:
            fd = FillerDetailModel(session_id=session_id, filler_word=word, count=count)
            db.add(fd)
    db.commit()
    db.close()

def get_all_sessions():
    """Return all sessions ordered by date descending."""
    db = SessionLocal()
    rows = db.query(SessionModel).order_by(SessionModel.date.desc()).all()
    db.close()
    return [to_dict(r) for r in rows]

def get_session(session_id):
    """Return a single session by id."""
    db = SessionLocal()
    row = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    db.close()
    return to_dict(row)

def get_filler_details(session_id):
    """Return filler details for a session."""
    db = SessionLocal()
    rows = db.query(FillerDetailModel).filter(FillerDetailModel.session_id == session_id).all()
    db.close()
    return [to_dict(r) for r in rows]

def get_aggregate_filler_details():
    """Return total filler counts across all sessions."""
    db = SessionLocal()
    rows = db.query(
        FillerDetailModel.filler_word, 
        func.sum(FillerDetailModel.count).label('total')
    ).group_by(FillerDetailModel.filler_word).order_by(func.sum(FillerDetailModel.count).desc()).all()
    db.close()
    return [{"filler_word": r.filler_word, "total": r.total} for r in rows]

# --- Pathways CRUD ---

def upsert_pathways_project(path_name, project_number, project_name,
                            completed=False, completed_date=None):
    """Insert or update a pathways project."""
    db = SessionLocal()
    existing = db.query(PathwaysProgressModel).filter(
        PathwaysProgressModel.path_name == path_name,
        PathwaysProgressModel.project_number == project_number
    ).first()
    
    if existing:
        existing.project_name = project_name
        existing.completed = int(completed)
        existing.completed_date = completed_date
    else:
        new_proj = PathwaysProgressModel(
            path_name=path_name, project_number=project_number, project_name=project_name,
            completed=int(completed), completed_date=completed_date
        )
        db.add(new_proj)
    db.commit()
    db.close()

def get_pathways_progress(path_name):
    """Return all projects for a given path."""
    db = SessionLocal()
    rows = db.query(PathwaysProgressModel).filter(PathwaysProgressModel.path_name == path_name).order_by(PathwaysProgressModel.project_number).all()
    db.close()
    return [to_dict(r) for r in rows]

def toggle_project_complete(path_name, project_number, completed):
    """Mark a project as complete or incomplete."""
    db = SessionLocal()
    existing = db.query(PathwaysProgressModel).filter(
        PathwaysProgressModel.path_name == path_name,
        PathwaysProgressModel.project_number == project_number
    ).first()
    if existing:
        existing.completed = int(completed)
        existing.completed_date = datetime.now().strftime("%Y-%m-%d") if completed else None
        db.commit()
    db.close()

# --- Speech Outlines CRUD ---

def save_outline(title, opening, point1, point2, point3, conclusion, cta):
    """Save a speech outline."""
    db = SessionLocal()
    new_outline = SpeechOutlineModel(
        title=title, opening=opening, point1=point1, point2=point2, 
        point3=point3, conclusion=conclusion, cta=cta
    )
    db.add(new_outline)
    db.commit()
    db.refresh(new_outline)
    oid = new_outline.id
    db.close()
    return oid

def get_all_outlines():
    """Return all outlines ordered by creation date descending."""
    db = SessionLocal()
    rows = db.query(SpeechOutlineModel).order_by(SpeechOutlineModel.created_at.desc()).all()
    db.close()
    return [to_dict(r) for r in rows]

def get_outline(outline_id):
    """Return a single outline."""
    db = SessionLocal()
    row = db.query(SpeechOutlineModel).filter(SpeechOutlineModel.id == outline_id).first()
    db.close()
    return to_dict(row)

def delete_outline(outline_id):
    """Delete an outline by id."""
    db = SessionLocal()
    db.query(SpeechOutlineModel).filter(SpeechOutlineModel.id == outline_id).delete()
    db.commit()
    db.close()

# --- Demo Data Seeding ---

SAMPLE_TRANSCRIPTIONS = [
    "Good morning everyone. Um, today I want to talk about, like, the importance of public speaking. You know, it's actually one of the most valuable skills you can develop. Basically, when you can communicate your ideas clearly, uh, people listen. I mean, think about the great leaders throughout history. Right, they were all powerful speakers. So, um, let me share three tips that have helped me. First, practice regularly. Second, like, record yourself and watch it back. Third, join a supportive community like Toastmasters. Um, thank you for listening.",
    "Hello everyone. Today I'd like to share my experience with, um, overcoming fear of public speaking. You know, when I first started, I was terrified. Like, my hands would shake and my voice would crack. But, uh, I learned that preparation is key. Actually, the more you prepare, the more confident you become. So I started writing outlines, practicing in front of a mirror, and, um, timing myself. Basically, it changed everything. I mean, I went from being unable to speak to actually enjoying it. Thank you.",
    "Good afternoon. I'm here to talk about effective communication in the workplace. Um, we spend so much time communicating, yet we rarely think about how to do it better. Like, consider how many emails you send each day. Right, and how many of those are actually clear? Basically, there are three principles. First, be concise. Second, be specific. Third, uh, be empathetic. You know, when we apply these principles, everything improves. So, try it this week. Thank you.",
    "Today I want to discuss the art of storytelling. Stories are powerful because they connect us emotionally. When you tell a story, um, people lean in. They remember. The best speakers know this. So how do you become a better storyteller? Practice narrative structure. Have a clear beginning, middle, and end. Use vivid details. And most importantly, be authentic. I believe everyone has stories worth sharing. Thank you.",
    "Good evening fellow Toastmasters. My speech today is about time management. We all have the same 24 hours, um, yet some people accomplish so much more. Like, how do they do it? Well, I've studied this topic extensively. The answer is prioritization. You know, successful people focus on what matters most. They say no to distractions. Basically, they protect their time. So here's my challenge to you: identify your top three priorities this week and guard them fiercely. Thank you.",
    "Hello. I'd like to talk about the power of listening. We focus so much on speaking that we forget listening is half of communication. Actually, it might be even more important. When you truly listen to someone, you build trust. You show respect. And you learn. So how can we become better listeners? First, put away your phone. Second, make eye contact. Third, ask follow-up questions. It's simple but powerful. Thank you.",
    "Good morning. Today's topic is creativity and innovation. Many people think creativity is something you're born with. But research shows it's actually a skill that can be developed. Like any muscle, it gets stronger with practice. So how do you exercise your creativity? Try new experiences. Read widely. Collaborate with diverse people. And don't be afraid to fail. Some of the greatest innovations came from failures. Thank you for your time.",
    "Fellow Toastmasters, today I want to share lessons from my first year in this club. When I joined, I could barely introduce myself without stumbling. Now I stand here confidently delivering my eighth speech. The transformation has been remarkable. What made the difference? Consistent practice, constructive feedback, and a supportive community. If you're new here, keep showing up. The growth will come. Thank you.",
    "Today I'm going to talk about building resilience. Life throws challenges at all of us. The question isn't whether we'll face adversity, but how we'll respond. Resilient people share certain traits. They maintain perspective. They focus on what they can control. They lean on their support networks. And they view setbacks as learning opportunities. I've applied these principles in my own life and they have truly made a difference. Thank you.",
    "Good afternoon everyone. I want to discuss the future of remote work and how it changes communication. We've all adapted to video calls and virtual meetings. But have we adapted our communication skills? Speaking through a screen requires different techniques. You need to be more expressive, more concise, and more intentional about engagement. Make eye contact with the camera. Use gestures. Pause for questions. These small adjustments make a big impact on virtual presence. Thank you.",
]

def seed_demo_data():
    """Seed the database with 10 sample sessions showing improvement over time."""
    db = SessionLocal()
    existing = db.query(SessionModel).count()
    db.close()
    
    if existing > 0:
        return  # Already seeded

    base_date = datetime.now() - timedelta(days=90)

    # Parameters that improve over time
    filler_counts_over_time = [18, 16, 14, 8, 11, 6, 5, 3, 3, 2]
    wpm_over_time = [172, 165, 158, 148, 155, 142, 138, 135, 132, 130]
    vocab_scores = [0.52, 0.55, 0.58, 0.62, 0.60, 0.65, 0.67, 0.70, 0.72, 0.74]
    durations = [320, 350, 380, 400, 360, 420, 390, 410, 430, 400]

    filler_words_list = ["um", "uh", "like", "so", "you know", "basically",
                         "actually", "right", "i mean"]

    for i in range(10):
        session_date = (base_date + timedelta(days=i * 9)).strftime("%Y-%m-%d")
        session_id = create_session(
            date=session_date,
            duration_seconds=durations[i],
            audio_filename=f"demo_speech_{i+1}.wav",
            transcription=SAMPLE_TRANSCRIPTIONS[i],
            filler_count=filler_counts_over_time[i],
            wpm=wpm_over_time[i],
            vocabulary_score=vocab_scores[i],
            notes=f"Demo session {i+1}",
        )

        # Distribute filler counts across random filler words
        remaining = filler_counts_over_time[i]
        filler_dict = {}
        available = list(filler_words_list)
        random.seed(i)
        random.shuffle(available)
        for j, word in enumerate(available):
            if remaining <= 0:
                break
            if j == len(available) - 1:
                count = remaining
            else:
                count = random.randint(0, min(remaining, 5))
            if count > 0:
                filler_dict[word] = count
                remaining -= count

        insert_filler_details(session_id, filler_dict)
