from fastapi import FastAPI
from pydantic import BaseModel

from app.rag import ask_rag


app = FastAPI(
    title="RAG Reliability Lab",
    description="A small RAG API with retrieval diagnostics.",
    version="0.1.0",
)


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def root():
    return {
        "name": "RAG Reliability Lab",
        "status": "running",
    }


@app.post("/ask")
def ask(request: QuestionRequest):
    return ask_rag(request.question)