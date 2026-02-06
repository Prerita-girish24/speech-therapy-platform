from fastapi import APIRouter, UploadFile, File, Form
import uuid
import os
import whisper
from jiwer import wer
from datetime import datetime

from app.core.database import db   # ✅ MongoDB connection

router = APIRouter(prefix="/assessment", tags=["Assessment"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Load Whisper model once (CPU)
model = whisper.load_model("base")


@router.post("/upload")
async def upload_assessment(
    user_id: str = Form(...),
    sentence: str = Form(...),
    audio: UploadFile = File(...)
):
    assessment_id = str(uuid.uuid4())

    # ---------------- SAVE AUDIO ----------------
    audio_path = os.path.join(UPLOAD_DIR, f"{assessment_id}.wav")
    with open(audio_path, "wb") as f:
        f.write(await audio.read())

    # ---------------- TRANSCRIBE ----------------
    result = model.transcribe(audio_path)
    predicted_text = result["text"].strip()

    # ---------------- SCORE ----------------
    error_rate = wer(sentence.lower(), predicted_text.lower())
    score = max(0, min(100, int((1 - error_rate) * 100)))

    if score >= 85:
        feedback = "Excellent pronunciation and clarity."
    elif score >= 65:
        feedback = "Good speech with minor pronunciation issues."
    else:
        feedback = "Needs improvement. Focus on clear articulation."

    # ---------------- SAVE TO DB (CRITICAL FIX) ----------------
    assessment_doc = {
        "assessment_id": assessment_id,
        "user_id": user_id.strip(),
        "sentence": sentence,
        "transcription": predicted_text,
        "scores": {
            "overall_score": score,
            "weak_phonemes": []  # future expansion
        },
        "feedback": feedback,
        "created_at": datetime.utcnow()
    }

    await db.assessments.insert_one(assessment_doc)

    # ---------------- RESPONSE ----------------
    return {
        "assessment_id": assessment_id,
        "score": score,
        "spoken_text": predicted_text,
        "feedback": feedback
    }
