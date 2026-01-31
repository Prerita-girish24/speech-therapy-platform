from fastapi import APIRouter
from app.core.database import db

router = APIRouter(prefix="/progress", tags=["Progress"])

@router.get("/history/{user_id}")
async def assessment_history(user_id: str, limit: int = 10):
    
    user_id = user_id.strip()

    cursor = (
        db.assessments
        .find({"user_id": user_id})
        .sort("created_at", -1)
        .limit(limit)
    )

    history = []
    async for doc in cursor:
        history.append({
            "assessment_id": str(doc["_id"]),
            "sentence": doc["sentence"],
            "overall_score": doc["scores"]["overall_score"],
            "weak_phonemes": doc["scores"]["weak_phonemes"],
            "created_at": doc["created_at"]
        })

    return {
        "user_id": user_id,
        "count": len(history),
        "history": history
    }

@router.get("/summary/{user_id}")
async def progress_summary(user_id: str):
    user_id = user_id.strip()  # 🔥 ADD THIS

    cursor = db.assessments.find({"user_id": user_id})

    total = 0
    avg_score = 0
    phoneme_frequency = {}

    async for doc in cursor:
        total += 1
        avg_score += doc["scores"]["overall_score"]

        for ph in doc["scores"]["weak_phonemes"]:
            phoneme_frequency[ph] = phoneme_frequency.get(ph, 0) + 1

    if total == 0:
        return {
            "message": "No assessments yet"
        }

    return {
        "user_id": user_id,
        "total_attempts": total,
        "average_score": round(avg_score / total, 2),
        "most_problematic_phonemes": sorted(
            phoneme_frequency.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
    }
