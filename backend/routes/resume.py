from typing import Annotated

from fastapi import APIRouter, Form, HTTPException

from models import AnalysisResponse, AnalyzeRequest
from services import file_parser, gemini_client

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

    try:
        # One byte over the limit is enough for the parser to reject the file.
        content = request.resume.file.read(file_parser.MAX_FILE_BYTES + 1)
        resume_text = file_parser.extract_text(
            request.resume.filename or "", content
        )
    except file_parser.FileParseError as exc:
        raise HTTPException(400, str(exc)) from exc

    try:
        return gemini_client.analyze(resume_text, job_description)
    except gemini_client.GeminiError as exc:
        raise HTTPException(502, str(exc)) from exc
