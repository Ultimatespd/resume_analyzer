from pydantic import BaseModel


class PingGeminiResponse(BaseModel):
    model: str
    message: str
