from fastapi import APIRouter
from pydantic import BaseModel

from backend import llm_agent

router = APIRouter()


class AskRequest(BaseModel):
    question: str


@router.post("/api/ask")
def ask_agent(req: AskRequest):
    question = req.question.strip()
    if not question:
        return {"error": "Question is empty."}
    return llm_agent.ask(question)
