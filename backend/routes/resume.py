import logging
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException

import database
from models import (
    AnalysisListItem,
    AnalysisResponse,
    AnalyzeRequest,
    SavedAnalysis,
)
from services import file_parser, gemini_client

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_JOB_DESCRIPTION_CHARS = 50_000


# Sync handler for the same reason as ping_gemini: parsing and the SDK block.
@router.post("/analyze", response_model=AnalysisResponse)
def analyze(
    request: Annotated[AnalyzeRequest, Form(media_type="multipart/form-data")],
) -> AnalysisResponse:
    job_description = request.job_description.strip()
    if not job_description:
        raise HTTPException(400, "Job description is empty. Paste the job text.")
    if len(job_description) > MAX_JOB_DESCRIPTION_CHARS:
        raise HTTPException(
            400,
            "Job description is too long. The limit is "
            f"{MAX_JOB_DESCRIPTION_CHARS:,} characters.",
        )

    filename = request.resume.filename or ""
    try:
        # One byte over the limit is enough for the parser to reject the file.
        content = request.resume.file.read(file_parser.MAX_FILE_BYTES + 1)
        resume_text = file_parser.extract_text(filename, content)
    except file_parser.FileParseError as exc:
        raise HTTPException(400, str(exc)) from exc

    try:
        analysis = gemini_client.analyze(resume_text, job_description)
    except gemini_client.GeminiError as exc:
        raise HTTPException(502, str(exc)) from exc

    try:
        database.save_analysis(filename, resume_text, job_description, analysis)
        saved = True
    except Exception:
        # The analysis is still useful, so return it and let the UI warn.
        logger.exception("Saving the analysis failed")
        saved = False
    return AnalysisResponse(**analysis.model_dump(), saved=saved)


@router.get("/analyses", response_model=list[AnalysisListItem])
def list_analyses() -> list[AnalysisListItem]:
    return database.list_analyses()


@router.get("/analyses/{analysis_id}", response_model=SavedAnalysis)
def get_analysis(analysis_id: int) -> SavedAnalysis:
    analysis = database.get_analysis(analysis_id)
    if analysis is None:
        raise HTTPException(404, "Analysis not found.")
    return analysis
