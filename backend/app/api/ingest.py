import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from google.genai import errors

from app.core.database import SessionLocal

from app.schemas.ingest import (
    IngestRequest,
    IngestPreviewResponse,
    IngestResponse
)

from app.services.ingestion_service import IngestionService


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/ingest",
    tags=["Ingestion"]
)


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


@router.post(
    "/preview",
    response_model=IngestPreviewResponse
)
def preview_ingestion(
    request: IngestRequest,
    db: Session = Depends(get_db)
):

    try:

        service = IngestionService(db)

        return service.preview(request)

    except ValueError as exc:

        if "does not exist" in str(exc):
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            )

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except (RuntimeError, errors.APIError):

        logger.exception("AI preview failed")

        raise HTTPException(
            status_code=503,
            detail="AI extraction service is unavailable"
        )

    except SQLAlchemyError:

        logger.exception("Database error during preview")

        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


@router.post(
    "",
    response_model=IngestResponse
)
def ingest_memory(
    request: IngestRequest,
    db: Session = Depends(get_db)
):

    try:

        service = IngestionService(db)

        return service.ingest(request)

    except ValueError as exc:

        db.rollback()

        if "does not exist" in str(exc):
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            )

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except (RuntimeError, errors.APIError):

        db.rollback()

        logger.exception("AI ingestion failed")

        raise HTTPException(
            status_code=503,
            detail="AI extraction service is unavailable"
        )

    except SQLAlchemyError:

        db.rollback()

        logger.exception("Database ingestion failed")

        raise HTTPException(
            status_code=500,
            detail="Memory storage failed"
        )