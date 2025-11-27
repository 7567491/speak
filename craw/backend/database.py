from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import get_settings

settings = get_settings()

# Create engine
engine = create_engine(
    settings.database_url.replace("sqlite:///./", "sqlite:////home/speak/craw/"),
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Database Models
class Competitor(Base):
    __tablename__ = "competitors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    website = Column(String(500), nullable=False)
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    activities = relationship("Activity", back_populates="competitor")


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), unique=True, nullable=False)
    industry = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    activities = relationship("Activity", back_populates="customer")
    interests = relationship("Interest", back_populates="customer")


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    competitor_id = Column(Integer, ForeignKey("competitors.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    title = Column(String(500), nullable=False)
    content = Column(Text)
    date = Column(DateTime)
    url = Column(String(1000), unique=True)
    crawled_at = Column(DateTime, default=datetime.utcnow)

    competitor = relationship("Competitor", back_populates="activities")
    customer = relationship("Customer", back_populates="activities")
    participants = relationship("Participant", back_populates="activity")


class Participant(Base):
    __tablename__ = "participants"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activities.id"), nullable=False)
    name = Column(String(100), nullable=False)
    title = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)

    activity = relationship("Activity", back_populates="participants")


class Interest(Base):
    __tablename__ = "interests"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    topic = Column(String(100), nullable=False)
    weight = Column(Float, default=1.0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    customer = relationship("Customer", back_populates="interests")


class AnalysisTask(Base):
    __tablename__ = "analysis_tasks"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(200), nullable=False)
    competitor_names = Column(String(500))  # JSON list
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    current_step = Column(String(200))  # Current processing step description
    progress = Column(Integer, default=0)  # Progress percentage (0-100)
    report_path = Column(String(500))
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)


# Database initialization
def init_db():
    Base.metadata.create_all(bind=engine)

    # Insert default competitors
    db = SessionLocal()
    try:
        # Check if competitors already exist
        existing = db.query(Competitor).count()
        if existing == 0:
            default_competitors = [
                {"name": "AWS", "website": "https://aws.amazon.com/cn/"},
                {"name": "Azure", "website": "https://azure.microsoft.com/zh-cn/"},
                {"name": "Google Cloud", "website": "https://cloud.google.com/"},
                {"name": "阿里云", "website": "https://www.aliyun.com/"},
                {"name": "腾讯云", "website": "https://cloud.tencent.com/"},
            ]

            for comp in default_competitors:
                competitor = Competitor(**comp)
                db.add(competitor)

            db.commit()
            print("Default competitors inserted successfully")
        else:
            print(f"Database already has {existing} competitors")
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
