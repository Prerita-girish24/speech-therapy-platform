from app.ai.scoring import score_pronunciation
from app.ai.recommendation_engine import generate_recommendations_llm

def run_ai_pipeline(audio_path: str, sentence: str) -> dict:
    scoring_result = score_pronunciation(audio_path, sentence)

    weak_phonemes = scoring_result["weak_phonemes"]

    recommendations = {}
    if weak_phonemes:
        recommendations = generate_recommendations_llm(
            weak_phonemes=weak_phonemes,
            word_scores=scoring_result["word_scores"],
            overall_score=scoring_result["overall_score"]
        )

    return {
        "overall_score": scoring_result["overall_score"],
        "fluency": scoring_result["fluency"],
        "phoneme_scores": scoring_result["phoneme_scores"],
        "word_scores": scoring_result["word_scores"],
        "weak_phonemes": weak_phonemes,
        "recommendations": recommendations
    }
