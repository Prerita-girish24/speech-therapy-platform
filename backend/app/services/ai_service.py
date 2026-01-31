from app.ai.scoring import score_pronunciation
from app.ai.recommendation_engine import generate_recommendations_llm

def run_ai_pipeline(audio_path: str, sentence: str) -> dict:
    """
    Full AI pipeline:
    1. Score pronunciation
    2. Detect weak phonemes
    3. Ask Groq for explanations & practice
    """

    # 1️⃣ SCORE (your existing logic)
    scoring_result = score_pronunciation(
        audio_path=audio_path,
        sentence=sentence
    )

    weak_phonemes = scoring_result["weak_phonemes"]

    # 2️⃣ GROQ ONLY IF NEEDED
    recommendations = {}
    if weak_phonemes:
        recommendations = generate_recommendations_llm(
            weak_phonemes=weak_phonemes,
            word_scores=scoring_result["word_scores"],
            overall_score=scoring_result["overall_score"]
        )

    # 3️⃣ FINAL MERGE
    return {
        "overall_score": scoring_result["overall_score"],
        "fluency": scoring_result["fluency"],
        "phoneme_scores": scoring_result["phoneme_scores"],
        "word_scores": scoring_result["word_scores"],
        "weak_phonemes": weak_phonemes,
        "recommendations": recommendations
    }
