
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from firebase_admin import firestore

from api.firebase_auth import verify_admin


router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(verify_admin)],
)


def load_records(collection_name):
    """Read records from an existing Firestore collection."""

    db = firestore.client()

    records = []

    for document in db.collection(collection_name).stream():
        record = document.to_dict() or {}

        created_at = record.get("created_at")

        if created_at is not None:
            record["created_at"] = created_at.isoformat()

        records.append(record)

    records.sort(
        key=lambda item: item.get("created_at") or "",
        reverse=True,
    )

    return records


@router.get("/overview")
def admin_overview():
    """Return administrator dashboard statistics."""

    try:
        reviews = load_records("response_reviews")
        feedback = load_records("response_feedback")

        return {
            "success": True,
            "total_reviewed_responses": len(reviews),
            "flagged_responses": sum(
                1 for item in reviews
                if item.get("review_status") == "needs_review"
            ),
            "responses_without_review_flags": sum(
                1 for item in reviews
                if item.get("review_status") == "no_review_needed"
            ),
            "helpful_feedback": sum(
                1 for item in feedback
                if item.get("rating") == "helpful"
            ),
            "not_helpful_feedback": sum(
                1 for item in feedback
                if item.get("rating") == "not_helpful"
            ),
            "total_feedback": len(feedback),
        }

    except Exception as error:
        print(
            f"Admin overview error: {type(error).__name__}: {error}",
            flush=True,
        )
        raise HTTPException(
            status_code=503,
            detail="Unable to load administrator statistics.",
        )


@router.get("/reviews")
def admin_reviews():
    """View recent response-quality review records."""

    try:
        records = load_records("response_reviews")

        return {
            "success": True,
            "total": len(records),
            "records": records[:50],
        }

    except Exception as error:
        print(
            f"Admin reviews error: {type(error).__name__}: {error}",
            flush=True,
        )
        raise HTTPException(
            status_code=503,
            detail="Unable to load response reviews.",
        )


@router.get("/feedback")
def admin_feedback():
    """View recent farmer feedback records."""

    try:
        records = load_records("response_feedback")

        return {
            "success": True,
            "total": len(records),
            "records": records[:50],
        }

    except Exception as error:
        print(
            f"Admin feedback error: {type(error).__name__}: {error}",
            flush=True,
        )
        raise HTTPException(
            status_code=503,
            detail="Unable to load farmer feedback.",
        )


@router.get("/knowledge-base")
def admin_knowledge_base(
    request: Request,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    """Read existing agricultural knowledge metadata without modifying it."""

    try:
        rag_service = request.app.state.rag_service

        collection = rag_service.rag_pipeline.collection

        result = collection.get(
            limit=limit,
            offset=offset,
            include=["metadatas"],
        )

        records = []

        for index, chunk_id in enumerate(result["ids"]):
            metadata = (
                result["metadatas"][index]
                if result["metadatas"]
                else {}
            )

            records.append({
                "chunk_id": chunk_id,
                "crop": metadata.get("crop"),
                "topic": metadata.get("topic"),
                "source": metadata.get("source"),
                "source_pdf_page": metadata.get("source_pdf_page"),
                "section": metadata.get("section"),
            })

        return {
            "success": True,
            "total_records": collection.count(),
            "limit": limit,
            "offset": offset,
            "records": records,
        }

    except Exception as error:
        print(
            f"Admin knowledge-base error: "
            f"{type(error).__name__}: {error}",
            flush=True,
        )
        raise HTTPException(
            status_code=503,
            detail="Unable to load agricultural knowledge records.",
        )
