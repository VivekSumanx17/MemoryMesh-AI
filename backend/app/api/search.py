from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.search import SearchRequest, SearchResponse
from app.services.search_service import search_memories


router = APIRouter(
    prefix="/api/search",
    tags=["Intelligent Search"]
)


@router.post("", response_model=SearchResponse)
def search(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    if not request.query.strip():
        raise HTTPException(
            status_code=422,
            detail="Search query cannot be empty."
        )

    return search_memories(db, request)
