from fastapi import APIRouter, UploadFile, File, Form
import shutil
import uuid
import os

router = APIRouter(prefix="/assessment", tags=["Assessment"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_assessment(
    user_id: str = Form(...),
    sentence: str = Form(...),
    audio: UploadFile = File(...)
):
    assessment_id = str(uuid.uuid4())

    file_path = os.path.join(UPLOAD_DIR, f"{assessment_id}_{audio.filename}")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(audio.file, buffer)

    # ⚠️ TEMPORARY MOCK RESULT (so frontend works)
    return {
        "assessment_id": assessment_id,
        "score": 78,
        "feedback": "Good clarity. Slight improvement needed in pronunciation."
    }
