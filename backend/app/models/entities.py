from datetime import datetime, timezone
from sqlalchemy import String, Integer, Float, Boolean, ForeignKey, JSON, Text, DateTime, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, mapped_column, relationship

def now(): return datetime.now(timezone.utc)

class Base(DeclarativeBase): pass

class GeneratedImage(Base):
    __tablename__="generated_images"
    id=mapped_column(String,primary_key=True)
    png=mapped_column(String,nullable=False)
    svg=mapped_column(String,nullable=False)
    seed=mapped_column(Integer,nullable=False)
    difficulty=mapped_column(String,nullable=False)
    created_at=mapped_column(DateTime(timezone=True),default=now)
    scene=relationship("SceneMetadata",back_populates="image",uselist=False,cascade="all, delete-orphan")
    challenge=relationship("Challenge",back_populates="image",uselist=False,cascade="all, delete-orphan")

class SceneMetadata(Base):
    __tablename__="scene_metadata"
    image_id=mapped_column(ForeignKey("generated_images.id",ondelete="CASCADE"),primary_key=True)
    data=mapped_column(JSON,nullable=False)
    image=relationship("GeneratedImage",back_populates="scene")

class Challenge(Base):
    __tablename__="challenges"
    id=mapped_column(String,primary_key=True)
    image_id=mapped_column(ForeignKey("generated_images.id",ondelete="CASCADE"),unique=True,nullable=False)
    saved=mapped_column(Boolean,default=True)
    question_revision=mapped_column(Integer,default=0,nullable=False)
    created_at=mapped_column(DateTime(timezone=True),default=now)
    image=relationship("GeneratedImage",back_populates="challenge")
    questions=relationship("Question",back_populates="challenge",cascade="all, delete-orphan",order_by="Question.id")

class Question(Base):
    __tablename__="questions"
    id=mapped_column(String,primary_key=True)
    challenge_id=mapped_column(ForeignKey("challenges.id",ondelete="CASCADE"),nullable=False)
    text=mapped_column(Text,nullable=False)
    category=mapped_column(String,nullable=False)
    difficulty=mapped_column(String,nullable=False)
    format=mapped_column(String,nullable=False)
    spec=mapped_column(JSON,nullable=False)
    challenge=relationship("Challenge",back_populates="questions")
    truth=relationship("GroundTruthAnswer",back_populates="question",uselist=False,cascade="all, delete-orphan")

class GroundTruthAnswer(Base):
    __tablename__="ground_truth_answers"
    question_id=mapped_column(ForeignKey("questions.id",ondelete="CASCADE"),primary_key=True)
    answer=mapped_column(JSON,nullable=False)
    method=mapped_column(String,nullable=False)
    question=relationship("Question",back_populates="truth")

class AIModel(Base):
    __tablename__="ai_models"
    id=mapped_column(String,primary_key=True)
    provider=mapped_column(String,nullable=False)
    name=mapped_column(String,nullable=False)
    is_mock=mapped_column(Boolean,nullable=False)

class EvaluationRun(Base):
    __tablename__="evaluation_runs"
    id=mapped_column(String,primary_key=True)
    model_id=mapped_column(ForeignKey("ai_models.id"),nullable=False)
    model=relationship("AIModel")
    status=mapped_column(String,nullable=False)
    created_at=mapped_column(DateTime(timezone=True),default=now)
    results=relationship("EvaluationResult",cascade="all, delete-orphan")

class EvaluationResult(Base):
    __tablename__="evaluation_results"
    id=mapped_column(String,primary_key=True)
    run_id=mapped_column(ForeignKey("evaluation_runs.id",ondelete="CASCADE"),nullable=False)
    question_id=mapped_column(ForeignKey("questions.id",ondelete="SET NULL"),nullable=True)
    question_text=mapped_column(Text,nullable=False)
    category=mapped_column(String,nullable=False)
    difficulty=mapped_column(String,nullable=False)
    expected=mapped_column(JSON,nullable=False)
    response=mapped_column(JSON,nullable=True)
    correct=mapped_column(Boolean,nullable=False)
    status=mapped_column(String,nullable=False)
    latency_ms=mapped_column(Float,nullable=False)
    usage=mapped_column(JSON,nullable=True)
    error=mapped_column(Text,nullable=True)

class BenchmarkReport(Base):
    __tablename__="benchmark_reports"
    id=mapped_column(String,primary_key=True)
    created_at=mapped_column(DateTime(timezone=True),default=now)
    format=mapped_column(String,nullable=False)
    filters=mapped_column(JSON,nullable=False)
    snapshot=mapped_column(JSON,nullable=False)

