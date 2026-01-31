def score_pronunciation(audio_path: str, sentence: str) -> dict:
    """
    Wraps phoneme alignment + embeddings + scoring
    """

    # TODO: hook your existing pipeline here
    # (alignment → embeddings → similarity)

    phoneme_scores = {
        "TH": 0.62,
        "R": 0.58,
        "S": 0.91
    }

    word_scores = {
        "this": 0.65,
        "rabbit": 0.59
    }

    weak_phonemes = [
        p for p, s in phoneme_scores.items() if s < 0.7
    ]

    overall_score = int(sum(phoneme_scores.values()) / len(phoneme_scores) * 100)
    fluency = round(overall_score / 100, 2)

    return {
        "phoneme_scores": phoneme_scores,
        "word_scores": word_scores,
        "weak_phonemes": weak_phonemes,
        "overall_score": overall_score,
        "fluency": fluency
    }
