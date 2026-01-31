from fastapi import APIRouter
from app.ai.recommendation_engine import generate_recommendations_llm

router = APIRouter()

@router.post("/recommendations")
async def generate_recommendations(payload: dict):
    weak_phonemes = payload.get("weak_phonemes", [])
    word_scores = payload.get("word_scores", {})
    overall_score = payload.get("overall_score", 0)

    try:
        data = generate_recommendations_llm(
            weak_phonemes, word_scores, overall_score
        )
    except Exception as e:
        return {
            "error": "LLM response parsing failed",
            "details": str(e)
        }

    return {
        "recommendations": data,
        "meta": {
            "weak_phonemes": weak_phonemes,
            "overall_score": overall_score
        }
    }
