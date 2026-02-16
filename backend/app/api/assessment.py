from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.core.database import db
from datetime import datetime
from app.services.ai_service import run_ai_pipeline
from app.ai.audio_preprocessing import clean_audio
from bson import ObjectId
import os
import uuid

router = APIRouter(prefix="/assessment", tags=["Assessment"])

UPLOAD_DIR = "uploads"


@router.post("/upload")
async def upload_audio(
    user_id: str = Form(...),
    sentence: str = Form(...),
    audio: UploadFile = File(...)
):
    print("📁 filename:", audio.filename)
    print("📦 content-type:", audio.content_type)

    user_id = user_id.strip()
    sentence = sentence.strip()

    if not user_id:
        raise HTTPException(status_code=400, detail="Invalid user_id")

    if not audio.filename or not audio.filename.lower().endswith(".wav"):
        raise HTTPException(status_code=400, detail="Only WAV files allowed")

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    raw_filename = f"{uuid.uuid4()}.wav"
    raw_path = os.path.join(UPLOAD_DIR, raw_filename)

    try:
        with open(raw_path, "wb") as f:
            f.write(await audio.read())
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to save audio")

    # Clean audio
    try:
        cleaned_audio_path, duration = clean_audio(raw_path)
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid audio: {str(e)}"
        )

    print("⏱ duration after cleaning:", duration)

    # Block fake attempts
    if duration < 0.5:
        raise HTTPException(
            status_code=400,
            detail="Audio too short to be a valid attempt"
        )

    # Run AI (CLEANED audio only)
    try:
        ai_result = run_ai_pipeline(cleaned_audio_path, sentence)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI processing failed: {str(e)}"
        )

    if ai_result.get("overall_score", 0) == 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid pronunciation attempt"
        )

    print("🧠 AI result:", ai_result)

    # Store assessment
    assessment_doc = {
        "user_id": user_id,
        "sentence": sentence,
        "audio_path": cleaned_audio_path,
        "duration": duration,

        "scores": {
            "phoneme_scores": ai_result["phoneme_scores"],
            "word_scores": ai_result["word_scores"],
            "weak_phonemes": ai_result["weak_phonemes"],
            "overall_score": ai_result["overall_score"],
            "fluency": ai_result["fluency"]
        },

        "recommendations": ai_result["recommendations"],
        "recommendation_level": ai_result["recommendation_level"],

        "status": "completed",
        "created_at": datetime.utcnow()
    }

    result = await db.assessments.insert_one(assessment_doc)

    return {
        "message": "Assessment completed successfully",
        "assessment_id": str(result.inserted_id),
        "scores": assessment_doc["scores"],
        "recommendations": assessment_doc["recommendations"],
        "level": assessment_doc["recommendation_level"]
    }


@router.get("/{assessment_id}")
async def get_assessment(assessment_id: str):
    doc = await db.assessments.find_one(
        {"_id": ObjectId(assessment_id)}
    )

    if not doc:
        raise HTTPException(status_code=404, detail="Assessment not found")

    return {
        "assessment_id": str(doc["_id"]),
        "sentence": doc["sentence"],
        "scores": doc["scores"],
        "recommendations": doc.get("recommendations", {}),
        "level": doc.get("recommendation_level"),
        "created_at": doc["created_at"]
    }