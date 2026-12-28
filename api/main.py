
import os
from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form,
    Depends,
    Request,
)
from fastapi.middleware.cors import CORSMiddleware

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from api.voice_service import transcribe_audio
from api.tts_service import synthesize_speech

from api.schemas import (
    QuestionRequest,
    QuestionResponse,
    FeedbackRequest,
)
from api.rag_service import RAGService
from api.scheme_service import GovernmentSchemeService
from rag_pipeline.language_config import get_supported_languages

from api.firebase_auth import verify_firebase_token

import hashlib

from firebase_admin import firestore
from google.api_core.exceptions import AlreadyExists
from api.admin_routes import router as admin_router


rag_service = None
scheme_service = None

# Rate limiting configuration
limiter = Limiter(key_func=get_remote_address)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and close the RAG and government scheme services."""

    global rag_service, scheme_service

    print("Starting Smart Farming Assistant API...")

    try:
        rag_service = RAGService()
        scheme_service = GovernmentSchemeService()
        app.state.rag_service = rag_service

        if not scheme_service.is_ready:
            raise RuntimeError(
                "Government scheme data could not be loaded."
            )

        print("Backend service is ready.")
        print("Government scheme service is ready.")

        yield

    finally:
        if rag_service is not None:
            try:
                rag_service.close()
            except Exception as error:
                print(f"Service cleanup warning: {error}")

        rag_service = None
        scheme_service = None
        app.state.rag_service = None

        print("Smart Farming Assistant API stopped.")

app = FastAPI(
    title="Smart Farming Assistant API",
    description=(
        "Multilingual agricultural guidance using "
        "RAG, ChromaDB and Gemini."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(admin_router)

# Register rate limiter
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        *[origin.strip().rstrip("/") for origin in os.getenv("FRONTEND_ORIGINS", "").split(",") if origin.strip()],
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "success": True,
        "message": "Smart Farming Assistant API is running.",
        "documentation": "/docs",
    }


@app.get("/health")
def health():
    if rag_service is None:
        raise HTTPException(
            status_code=503,
            detail="RAG service is not initialized.",
        )

    return {
        "success": True,
        "status": "healthy",
        "message": "RAG service is ready.",
    }


@app.get("/languages")
def languages():
    supported = get_supported_languages()

    return {
        "success": True,
        "languages": [
            {
                "code": code,
                "name": details["name"],
                "native_name": details["native_name"],
            }
            for code, details in supported.items()
        ],
    }


@app.get("/schemes")
@limiter.limit("10/minute")
def get_government_schemes(
    request: Request,
    current_user: dict = Depends(verify_firebase_token),
):
    if scheme_service is None:
        raise HTTPException(
            status_code=503,
            detail="Government scheme service is not available."
        )

    try:
        return scheme_service.get_catalog()
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Government scheme information is temporarily unavailable."
        )

@app.post("/ask", response_model=QuestionResponse)
@limiter.limit("10/minute")
def ask_question(
    request: Request,
    payload: QuestionRequest,
    current_user: dict = Depends(verify_firebase_token),
):
    if rag_service is None:
        raise HTTPException(
            status_code=503,
            detail="RAG service is not available.",
        )

    try:
        result = rag_service.ask_question(
            question=payload.question,
            language=payload.language,
            language_hint=payload.language_hint,
        )

        try:
            uid = current_user.get("uid")

            if uid:
                db = firestore.client()

                review_document = db.collection(
                    "response_reviews"
                ).document(result["response_id"])

                review_document.set({
                    "uid": uid,
                    "response_id": result["response_id"],
                    "retrieved_chunks": result["retrieved_chunks"],
                    "citation_count": len(result["citations"]),
                    "review_status": result["review_status"],
                    "review_reasons": result["review_reasons"],
                    "detected_crop": result["detected_crop"],
                    "language": result["language"],
                    "created_at": firestore.SERVER_TIMESTAMP,
                })

            else:
                print(
                    "Response review not saved: authenticated UID missing.",
                    flush=True,
                )

        except Exception as review_error:
            print(
                f"RESPONSE REVIEW storage error: "
                f"{type(review_error).__name__}: {review_error}",
                flush=True,
            )

        return result
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:
        print(
            f"ASK endpoint error: {type(error).__name__}: {error}",
            flush=True,
        )
        raise HTTPException(
            status_code=502,
            detail=(
                "Unable to generate an answer currently. "
                "Please try again later."
            ),
        )


@app.post("/feedback")
@limiter.limit("20/minute")
def submit_feedback(
    request: Request,
    payload: FeedbackRequest,
    current_user: dict = Depends(verify_firebase_token),
):
    """Save one feedback rating per authenticated farmer response."""

    uid = current_user.get("uid")

    if not uid:
        raise HTTPException(
            status_code=401,
            detail="Authenticated user ID is missing.",
        )

    try:
        db = firestore.client()

        document_id = hashlib.sha256(
            f"{uid}:{payload.response_id}".encode("utf-8")
        ).hexdigest()

        feedback_document = (
            db.collection("response_feedback")
            .document(document_id)
        )

        feedback_document.create({
            "uid": uid,
            "response_id": str(payload.response_id),
            "rating": payload.rating,
            "created_at": firestore.SERVER_TIMESTAMP,
        })

        return {
            "success": True,
            "message": "Feedback submitted successfully.",
            "response_id": str(payload.response_id),
            "rating": payload.rating,
        }

    except AlreadyExists:
        raise HTTPException(
            status_code=409,
            detail="Feedback has already been submitted for this response.",
        )

    except Exception as error:
        print(
            f"FEEDBACK endpoint error: {type(error).__name__}: {error}",
            flush=True,
        )

        raise HTTPException(
            status_code=503,
            detail="Unable to save feedback currently. Please try again.",
        )

@app.post("/voice/transcribe")
@limiter.limit("5/minute")
def voice_transcription(
    request: Request,
    file: UploadFile = File(...),
    current_user: dict = Depends(verify_firebase_token),
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No audio file was provided.",
        )

    try:
        result = transcribe_audio(file.file)

        return {
            "success": True,
            "transcript": result["transcript"],
            "language_code": result["language_code"],
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to transcribe audio. Please try again.",
        )

    finally:
        file.file.close()


@app.post("/voice/speak")
@limiter.limit("10/minute")
def voice_speak(
    request: Request,
    text: str = Form(...),
    language: str = Form("en"),
    current_user: dict = Depends(verify_firebase_token),
):
    try:
        audio_bytes = synthesize_speech(
            text=text,
            language=language,
        )

        from fastapi.responses import Response

        return Response(
            content=audio_bytes,
            media_type="audio/wav",
            headers={
                "Content-Disposition": "inline; filename=answer.wav"
            },
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to generate speech. Please try again.",
        )
