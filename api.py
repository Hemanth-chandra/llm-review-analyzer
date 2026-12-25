from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import service

app = FastAPI(title="Text-to-SQL agent API", version="1.0",
              description="Ask the Chinook music store database in English.")


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=300,
                          examples=["Which 3 artists earned the most revenue?"])


class AskResponse(BaseModel):
    status: str            # "ok", "refused" or "failed"
    answer: str
    sql: str
    columns: list[str]
    rows: list[list]
    tries: int
    tokens: int


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask_question(req: AskRequest):
    try:
        return service.answer_question(req.question.strip())
    except Exception as e:                      # Groq down, rate limit, network
        raise HTTPException(status_code=503,
                            detail=f"LLM service unavailable: {type(e).__name__}")