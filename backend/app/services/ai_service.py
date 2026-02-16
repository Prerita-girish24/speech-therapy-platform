from app.ai.scoring import score_pronunciation
from app.ai.word_scoring import score_words
from app.ai.recommendation_engine import generate_recommendations_llm

def run_ai_pipeline(audio_path: str, sentence: str) -> dict:
    scoring_result = score_pronunciation(audio_path, sentence)

    phoneme_scores = scoring_result["phoneme_scores"]
    word_scores = score_words(sentence, phoneme_scores)
    weak_phonemes = scoring_result["weak_phonemes"]
    overall_score = scoring_result["overall_score"]

    # ✅ Derive recommendation level
    if overall_score >= 90:
        recommendation_level = "advanced"
    elif overall_score >= 75:
        recommendation_level = "practice"
    elif overall_score >= 50:
        recommendation_level = "remedial"
    else:
        recommendation_level = "basic"

    # ✅ ALWAYS generate recommendations 
    recommendations = generate_recommendations_llm(
        weak_phonemes=weak_phonemes,
        word_scores=word_scores,
        overall_score=overall_score
    )

    return {
        "overall_score": overall_score,
        "fluency": scoring_result["fluency"],
        "phoneme_scores": phoneme_scores,
        "word_scores": word_scores,
        "weak_phonemes": weak_phonemes,
        "recommendations": recommendations,
        "recommendation_level": recommendation_level  # ✅ ADD THIS
    }
