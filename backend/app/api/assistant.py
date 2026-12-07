from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.assistant import (
    AssistantRequest,
    AssistantResponse
)

from app.services.assistant_service import ask_assistant


router = APIRouter(
    prefix="/api/assistant",
    tags=["AI Memory Assistant"]
)


@router.post("/ask", response_model=AssistantResponse)
def ask(
    request: AssistantRequest,
    db: Session = Depends(get_db)
):

    if not request.question.strip():

        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty."
        )

    return ask_assistant(db, request)