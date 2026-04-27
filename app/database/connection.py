import os
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./agents_data.db")

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class WorkflowLog(Base):
    __tablename__ = "workflow_logs"

    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(String(100), index=True)
    input_source = Column(String(255))
    step_name = Column(String(100))
    status = Column(String(50))
    agent_thoughts = Column(Text)
    action_taken = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def save_log(workflow_id: str, input_source: str, step_name: str, status: str, agent_thoughts: str, action_taken: str):
    db = SessionLocal()
    try:
        log_entry = WorkflowLog(
            workflow_id=workflow_id,
            input_source=input_source,
            step_name=step_name,
            status=status,
            agent_thoughts=agent_thoughts,
            action_taken=action_taken
        )
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)
        return log_entry
    finally:
        db.close()
