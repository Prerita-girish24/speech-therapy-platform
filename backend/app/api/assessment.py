from fastapi import APIRouter, UploadFile, Form
from app.db.mongo import db
from datetime import datetime
import whisper
import tempfile
import os
import uuid

router = APIRouter()
model = whisper.load_model("base")


@router.post("/assessment/upload")
async def upload_assessment(
    user_id: str = Form(...),
    sentence: str = Form(...),
    audio: UploadFile = None
):
    try:
        # ---- Save audio temporarily ----
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp:
            tmp.write(await audio.read())
            audio_path = tmp.name

        # ---- Transcribe ----
        result = model.transcribe(audio_path)
        spoken_text = result.get("text", "").strip()

        os.remove(audio_path)

        # ---- Base score logic ----
        if not spoken_text:
            base_score = 0
        else:
            base_score = min(
                100,
                int(len(spoken_text) / max(len(sentence), 1) * 100)
            )

        # ---- Skill-wise scores ----
        pronunciation = max(min(base_score, 100), 0)
        fluency = max(min(base_score - 5, 100), 0)
        clarity = max(min(base_score - 10, 100), 0)

        overall = int((pronunciation + fluency + clarity) / 3)

        # ---- Feedback ----
        if overall >= 80:
            feedback = "Good clarity and pronunciation. Keep it up."
        elif overall >= 50:
            feedback = "Fair attempt. Focus on pronunciation and pacing."
        else:
            feedback = "Needs improvement. Focus on clear articulation."

        # ---- Session metadata ----
        session_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()

        # ---- SAVE TO MONGODB ----
        assessment_doc = {
            "user_id": user_id,
            "pronunciation": pronunciation,
            "fluency": fluency,
            "clarity": clarity,
            "overall": overall,
            "spoken_text": spoken_text,
            "created_at": timestamp
        }

        await db.assessments.insert_one(assessment_doc)

        # ---- RESPONSE ----
        return {
            "session_id": session_id,
            "user_id": user_id,
            "timestamp": timestamp.isoformat(),
            "scores": {
                "pronunciation": pronunciation,
                "fluency": fluency,
                "clarity": clarity,
                "overall": overall
            },
            "spoken_text": spoken_text,
            "feedback": feedback
        }

    except Exception as e:
        print("ASSESSMENT ERROR:", e)
        return {
            "session_id": None,
            "user_id": user_id,
            "timestamp": None,
            "scores": {
                "pronunciation": 0,
                "fluency": 0,
                "clarity": 0,
                "overall": 0
            },
            "spoken_text": "",
            "feedback": "Error analyzing speech."
        }
