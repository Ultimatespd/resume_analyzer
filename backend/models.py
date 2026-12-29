from datetime import datetime
from typing import Literal

from fastapi import UploadFile
from pydantic import BaseModel, Field


class PingGeminiResponse(BaseModel):
    model: str
    message: str


class AnalyzeRequest(BaseModel):
    resume: UploadFile
    # Defaults to empty so the route can return one clear message for both a
    # missing and a blank job description.
    job_description: str = ""


class Recommendation(BaseModel):
    category: Literal["missing_keywords", "phrasing", "skill_gap", "formatting"]
    text: str


# What Gemini returns. Its JSON schema is sent with the request, and a docstring
# would become part of that schema.
class Analysis(BaseModel):
    score: int = Field(ge=0, le=100)
    summary: str
    recommendations: list[Recommendation] = Field(min_length=1)


class AnalysisResponse(Analysis):
    saved: bool


class SavedAnalysis(Analysis):
    id: int
    created_at: datetime
    resume_filename: str
    job_description: str


class AnalysisListItem(BaseModel):
    id: int
    created_at: datetime
    resume_filename: str
    job_description_preview: str
    score: int
