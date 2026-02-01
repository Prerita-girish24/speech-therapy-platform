import json
import os

def load_reference_embeddings():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    ref_path = os.path.join(
        BASE_DIR,
        "..",
        "assets",
        "reference_phoneme_embeddings.json"
    )

    with open(ref_path, "r", encoding="utf-8") as f:
        return json.load(f)
