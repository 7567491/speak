"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# Competitor schemas
class CompetitorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    website: str = Field(..., min_length=1, max_length=500)
    enabled: bool = True


class CompetitorCreate(CompetitorBase):
    pass


class CompetitorResponse(CompetitorBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# Customer schemas
class CustomerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    industry: Optional[str] = Field(None, max_length=100)


class CustomerCreate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# Analysis Task schemas
class AnalysisTaskCreate(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=200)
    competitor_names: List[str] = Field(..., min_length=1)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class AnalysisTaskResponse(BaseModel):
    id: int
    customer_name: str
    competitor_names: str
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    status: str
    current_step: Optional[str] = None
    progress: Optional[int] = 0
    report_path: Optional[str]
    error_message: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    model_config = {"from_attributes": True}


# Health check schema
class HealthResponse(BaseModel):
    status: str
    message: str
    timestamp: datetime
    version: str = "1.0.0"


# Report schemas
class ReportListItem(BaseModel):
    id: int
    customer_name: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime]

    model_config = {"from_attributes": True}
