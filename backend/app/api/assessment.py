from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.core.database import db
from datetime import datetime
from app.services.ai_service import run_ai_pipeline
import os
import uuid
from bson import ObjectId


router = APIRouter(prefix="/assessment", tags=["Assessment"])

UPLOAD_DIR = "uploads"


@router.post("/upload")
async def upload_audio(
    user_id: str = Form(...),
    sentence: str = Form(...),
    audio: UploadFile = File(...)
):
    # 1️⃣ Sanitize inputs
    user_id = user_id.strip()
    sentence = sentence.strip()

    if not user_id:
        raise HTTPException(status_code=400, detail="Invalid user_id")

    # 2️⃣ Validate audio file
    if not audio.filename or not audio.filename.lower().endswith(".wav"):
        raise HTTPException(status_code=400, detail="Only WAV files allowed")

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    filename = f"{uuid.uuid4()}.wav"
    file_path = os.path.join(UPLOAD_DIR, filename)

    try:
        with open(file_path, "wb") as f:
            f.write(await audio.read())
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to save audio file")

    # 3️⃣ Run AI pipeline
    try:
        ai_result = run_ai_pipeline(file_path, sentence)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI processing failed: {str(e)}"
        )

    # 4️⃣ Prepare DB document
    assessment_doc = {
        "user_id": user_id,
        "sentence": sentence,
        "audio_path": file_path,

        "scores": {
            "phoneme_scores": ai_result.get("phoneme_scores", {}),
            "word_scores": ai_result.get("word_scores", {}),
            "weak_phonemes": ai_result.get("weak_phonemes", []),
            "overall_score": ai_result.get("overall_score", 0),
            "fluency": ai_result.get("fluency", 0.0),
        },

        "recommendations": ai_result.get("recommendations", {}),

        "status": "completed",
        "created_at": datetime.utcnow()
    }

    # 5️⃣ Store in MongoDB
    result = await db.assessments.insert_one(assessment_doc)

    # 6️⃣ Return response
    return {
        "message": "Assessment completed successfully",
        "assessment_id": str(result.inserted_id),
        "scores": assessment_doc["scores"],
        "recommendations": assessment_doc["recommendations"]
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
        "recommendations": doc.get("recommendations", {}),
        "created_at": doc["created_at"]
    }
