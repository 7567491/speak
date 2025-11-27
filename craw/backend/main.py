"""
FastAPI Main Application
Implements all API endpoints following TDD approach
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import json
import os

from database import get_db, init_db, Competitor, AnalysisTask
from app.schemas import (
    CompetitorCreate, CompetitorResponse,
    AnalysisTaskCreate, AnalysisTaskResponse,
    HealthResponse, ReportListItem
)
from config import get_settings

settings = get_settings()

# Initialize FastAPI app
app = FastAPI(
    title="Competitor Analysis API",
    description="API for analyzing competitor market activities",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    # Only init database if not in test mode
    import os
    if not os.environ.get("TESTING"):
        init_db()
        print(f"API server started on port {settings.api_port}")


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint
    Returns service status and version
    """
    return HealthResponse(
        status="healthy",
        message="Competitor Analysis API is running",
        timestamp=datetime.utcnow(),
        version="1.0.0"
    )


@app.get("/api/competitors", response_model=List[CompetitorResponse], tags=["Competitors"])
async def get_competitors(db: Session = Depends(get_db)):
    """
    Get all competitors
    Returns list of all competitors in the database
    """
    competitors = db.query(Competitor).filter(Competitor.enabled == True).all()
    return competitors


@app.post("/api/competitors", response_model=CompetitorResponse, status_code=status.HTTP_201_CREATED, tags=["Competitors"])
async def create_competitor(competitor: CompetitorCreate, db: Session = Depends(get_db)):
    """
    Create a new competitor
    Requires unique name
    """
    # Check if competitor already exists
    existing = db.query(Competitor).filter(Competitor.name == competitor.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Competitor with name '{competitor.name}' already exists"
        )

    # Create new competitor
    db_competitor = Competitor(
        name=competitor.name,
        website=competitor.website,
        enabled=competitor.enabled
    )
    db.add(db_competitor)
    db.commit()
    db.refresh(db_competitor)

    return db_competitor


@app.post("/api/analyze", response_model=AnalysisTaskResponse, status_code=status.HTTP_201_CREATED, tags=["Analysis"])
async def submit_analysis_task(task: AnalysisTaskCreate, db: Session = Depends(get_db)):
    """
    Submit a new analysis task
    Creates a background task to analyze competitor activities
    """
    # Convert competitor list to JSON string
    competitor_names_json = json.dumps(task.competitor_names)

    # Create analysis task
    db_task = AnalysisTask(
        customer_name=task.customer_name,
        competitor_names=competitor_names_json,
        start_date=task.start_date,
        end_date=task.end_date,
        status="pending"
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    # Trigger background task for crawling and analysis
    from scheduler.tasks import analyze_task
    analyze_task.delay(db_task.id)

    return db_task


@app.get("/api/tasks/{task_id}", response_model=AnalysisTaskResponse, tags=["Analysis"])
async def get_task_status(task_id: int, db: Session = Depends(get_db)):
    """
    Get analysis task status
    Returns current status and progress of the task
    """
    task = db.query(AnalysisTask).filter(AnalysisTask.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )

    return task


@app.get("/api/reports", response_model=List[ReportListItem], tags=["Reports"])
async def get_reports(db: Session = Depends(get_db)):
    """
    Get list of all analysis reports
    Returns all analysis tasks (can be filtered to show only completed ones)
    """
    # Return all tasks, ordered by creation date
    tasks = db.query(AnalysisTask).order_by(AnalysisTask.created_at.desc()).all()
    return tasks


@app.get("/api/reports/{task_id}", tags=["Reports"])
async def download_report(task_id: int, db: Session = Depends(get_db)):
    """
    Download PDF report for a completed task
    Returns PDF file if available
    """
    task = db.query(AnalysisTask).filter(AnalysisTask.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )

    if task.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Task is not completed yet. Current status: {task.status}"
        )

    if not task.report_path or not os.path.exists(task.report_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report file not found"
        )

    return FileResponse(
        path=task.report_path,
        media_type="application/pdf",
        filename=f"report_{task_id}.pdf"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
