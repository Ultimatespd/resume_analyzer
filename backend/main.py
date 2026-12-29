import logging
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import database
from routes import ping, resume

load_dotenv(Path(__file__).parent / ".env")

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    yield


app = FastAPI(title="Resume Analyzer API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ping.router, prefix="/api")
app.include_router(resume.router, prefix="/api")


# Without this, the 500 has no CORS headers and the UI cannot read the error.
@app.exception_handler(sqlite3.Error)
def handle_database_error(request: Request, exc: sqlite3.Error) -> JSONResponse:
    logger.error("Database request failed", exc_info=exc)
    return JSONResponse(
        {"detail": "Could not read saved analyses. Check the backend logs."},
        status_code=500,
    )
