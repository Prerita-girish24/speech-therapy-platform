import librosa
import soundfile as sf
import numpy as np
import os
import uuid


def clean_audio(
    input_path: str,
    output_dir: str = "uploads/cleaned",
    target_sr: int = 16000
):
    """
    Clean audio safely for AI processing.

    - Accepts any format librosa supports (wav, webm, mp3, m4a, etc.)
    - Resamples to 16k
    - Normalizes amplitude
    - Trims silence
    """

    os.makedirs(output_dir, exist_ok=True)

    # ----------------------------
    # LOAD AUDIO SAFELY
    # ----------------------------
    try:
        audio, sr = librosa.load(input_path, sr=target_sr)
    except Exception as e:
        print("❌ Audio loading failed:", e)
        raise ValueError("Unsupported or corrupted audio file")

    if audio is None or len(audio) == 0:
        raise ValueError("Empty audio file")

    # ----------------------------
    # NORMALIZE
    # ----------------------------
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        audio = audio / max_val

    # ----------------------------
    # TRIM SILENCE
    # ----------------------------
    try:
        audio, _ = librosa.effects.trim(audio, top_db=25)
    except Exception as e:
        print("⚠ Silence trim failed:", e)

    if len(audio) == 0:
        raise ValueError("Audio became empty after trimming")

    duration = len(audio) / target_sr

    # ----------------------------
    # SAVE CLEANED FILE
    # ----------------------------
    cleaned_filename = f"{uuid.uuid4()}.wav"
    cleaned_path = os.path.join(output_dir, cleaned_filename)

    sf.write(cleaned_path, audio, target_sr)

    return cleaned_path, duration
