from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.core.database import db
from datetime import datetime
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
    user_id = user_id.strip()
    sentence = sentence.strip()

    if not user_id or not sentence:
        raise HTTPException(status_code=400, detail="Invalid input")

    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    filename = f"{uuid.uuid4()}.webm"
    audio_path = os.path.join(UPLOAD_DIR, filename)

    with open(audio_path, "wb") as f:
        f.write(audio_bytes)

    # ✅ TEMP MOCK AI RESULT (NOT 0)
    scores = {
        "phoneme_scores": {"br": 0.65, "la": 0.7},
        "word_scores": {"brown": 0.6, "lazy": 0.68},
        "weak_phonemes": ["br", "la"],
        "overall_score": 78,
        "fluency": 72
    }

    recommendations = {
        "tips": [
            "Slow down slightly while speaking",
            "Practice consonant blends like 'br'",
            "Repeat vowel clarity exercises"
        ]
    }

    assessment_doc = {
        "user_id": user_id,
        "sentence": sentence,
        "audio_path": audio_path,
        "scores": scores,
        "recommendations": recommendations,
        "status": "completed",
        "created_at": datetime.utcnow()
    }

    result = await db.assessments.insert_one(assessment_doc)

    # 🔥 THIS IS THE KEY FIX
    return {
        "message": "Assessment completed successfully",
        "assessment_id": str(result.inserted_id),
        "scores": scores,
        "recommendations": recommendations
    }


@router.get("/{assessment_id}")
async def get_assessment(assessment_id: str):
    doc = await db.assessments.find_one({"_id": ObjectId(assessment_id)})

    if not doc:
        raise HTTPException(status_code=404, detail="Assessment not found")

    return {
        "assessment_id": str(doc["_id"]),
        "sentence": doc["sentence"],
        "scores": doc["scores"],
        "recommendations": doc["recommendations"],
        "created_at": doc["created_at"]
    }
