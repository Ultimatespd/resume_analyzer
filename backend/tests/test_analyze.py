import io
import json
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from google.genai import errors
from pypdf import PdfWriter

from main import app
from models import Analysis
from services import file_parser, gemini_client

client = TestClient(app)

ANALYSIS = {
    "score": 72,
    "summary": "Good match.",
    "recommendations": [{"category": "skill_gap", "text": "Show Docker work."}],
}


@pytest.fixture
def gemini(monkeypatch):
    """Replace the Gemini call; records prompts and returns `reply`."""

    class Stub:
        reply = json.dumps(ANALYSIS)

    stub = Stub()
    stub.prompts = []

    def generate(prompt, config=None):
        stub.prompts.append(prompt)
        return stub.reply

    monkeypatch.setattr(gemini_client, "_generate", generate)
    return stub


def post(filename="cv.md", content=b"# Ada\nPython", job="Python developer"):
    return client.post(
        "/api/analyze",
        files={"resume": (filename, content)},
        data={"job_description": job},
    )


def make_pdf(text):
    """Build a minimal one-page PDF containing `text`."""
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objects = [
        b"<</Type/Catalog/Pages 2 0 R>>",
        b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
        b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R"
        b"/Resources<</Font<</F1 5 0 R>>>>>>",
        b"<</Length %d>>stream\n%s\nendstream" % (len(stream), stream),
        b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>",
    ]
    out = b"%PDF-1.4\n"
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj%s\nendobj\n" % (number, body)
    xref = len(out)
    out += b"xref\n0 6\n0000000000 65535 f \n"
    out += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    return out + b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % xref


def write_pdf(password=None):
    writer = PdfWriter()
    writer.add_blank_page(200, 200)
    if password:
        writer.encrypt(password)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


@pytest.mark.parametrize(
    "filename, content, expected",
    [
        ("cv.md", b"# Ada\nPython", "# Ada\nPython"),
        ("CV.PDF", make_pdf("Ada knows Python"), "Ada knows Python"),
    ],
)
def test_returns_analysis(gemini, filename, content, expected):
    response = post(filename, content)
    assert response.status_code == 200
    assert response.json() == {**ANALYSIS, "saved": True}
    assert expected in gemini.prompts[0]
    assert "Python developer" in gemini.prompts[0]


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"filename": "cv.docx"}, "Unsupported file type"),
        ({"content": b"x" * (file_parser.MAX_FILE_BYTES + 1)}, "too large"),
        ({"content": b"x" * 50_001}, "Resume text is too long"),
        ({"content": b"  \n"}, "No text found"),
        ({"content": b"\xff\xfe\x00"}, "UTF-8"),
        ({"filename": "cv.pdf", "content": b"not a pdf"}, "Could not read the PDF"),
        ({"filename": "cv.pdf", "content": write_pdf()}, "No text found"),
        ({"filename": "cv.pdf", "content": write_pdf("pw")}, "password-protected"),
        ({"job": ""}, "Job description is empty"),
        ({"job": "  \n"}, "Job description is empty"),
        ({"job": "x" * 50_001}, "Job description is too long"),
    ],
)
def test_bad_input_returns_400_without_calling_gemini(gemini, kwargs, message):
    response = post(**kwargs)
    assert response.status_code == 400
    assert message in response.json()["detail"]
    assert gemini.prompts == []


@pytest.mark.parametrize(
    "reply", ["not json", json.dumps({**ANALYSIS, "score": 101})]
)
def test_invalid_gemini_reply_returns_502(gemini, reply):
    gemini.reply = reply
    response = post()
    assert response.status_code == 502
    assert "unexpected response" in response.json()["detail"]


def test_gemini_failure_returns_502(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    response = post()
    assert response.status_code == 502
    assert "GEMINI_API_KEY" in response.json()["detail"]


def test_sends_instructions_and_schema_to_gemini(monkeypatch):
    sdk = MagicMock()
    generate = sdk.__enter__.return_value.models.generate_content
    generate.return_value.text = json.dumps(ANALYSIS)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(gemini_client.genai, "Client", lambda **kwargs: sdk)

    assert post().status_code == 200

    config = generate.call_args.kwargs["config"]
    assert config.system_instruction == gemini_client.ANALYSIS_INSTRUCTION
    assert config.response_mime_type == "application/json"
    assert config.response_json_schema == Analysis.model_json_schema()


def test_overloaded_gemini_returns_502_asking_to_retry(monkeypatch):
    sdk = MagicMock()
    generate = sdk.__enter__.return_value.models.generate_content
    generate.side_effect = errors.ServerError(503, {"error": {}})
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(gemini_client.genai, "Client", lambda **kwargs: sdk)

    response = post()
    assert response.status_code == 502
    assert "busy" in response.json()["detail"]
