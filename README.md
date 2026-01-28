# speech-therapy-platform
Intelligent Speech Therapy Platform with Adaptive Exercises
Weeks 5–6: Recommendation & Finetuning Module
 Overview
The Recommendation & Finetuning module builds on the pronunciation scoring results from previous weeks and provides personalized practice recommendations to users.
Based on detected weak phonemes and pronunciation scores, the system suggests targeted sentences and adapts feedback using configurable thresholds.

 Key Components Implemented
1. Weakness Mapping
Maps pronunciation scores to weak phonemes using configurable thresholds.

Identifies phonemes that require additional practice.

Implemented in:

ai/dataset/frontend/recommendation/weakness_mapper.py
2. Sentence Recommendation Engine
Maintains a sentence bank mapped to specific phonemes.

Recommends practice sentences based on detected weak phonemes.

Enables phoneme-focused and word-focused practice.

Implemented in:

ai/dataset/frontend/recommendation/recommender.py
ai/dataset/frontend/recommendation/sentence_bank.json
3. Threshold Finetuning
Uses configurable accuracy thresholds to determine pronunciation quality.

Allows easy tuning for stricter or relaxed feedback.

Implemented in:

ai/dataset/frontend/recommendation/thresholds.py
4. Feedback Loop
Simulates adaptive learning by updating recommendations based on user performance.

Improves recommendation relevance over time.

Implemented in:

ai/dataset/frontend/recommendation/feedbackloop.py
5. End-to-End Demo Execution
Demonstrates the complete flow:

Input pronunciation scores

Weak phoneme detection

Sentence recommendation output

Successfully tested via command line.

Implemented in:

ai/dataset/frontend/recommendation/demo_run.py
▶ How to Run the Recommendation Demo
From the project root directory:

cd ai/dataset/frontend/recommendation
python demo_run.py
Sample Output:

Weak phonemes detected

Recommended practice sentences grouped by phoneme

 Files Added in Weeks 5–6
ai/dataset/frontend/recommendation/
├── demo_run.py
├── weakness_mapper.py
├── recommender.py
├── thresholds.py
├── feedbackloop.py
├── sentence_bank.json
├── .gitignore

 Repository Hygiene
Added .gitignore to exclude Python cache files:
_pycache_/
*.pyc

Ensures a clean and maintainable repository.

 Outcome
This module completes the adaptive recommendation layer of the Intelligent Speech Therapy Platform by transforming pronunciation analysis into actionable, personalized practice guidance, supporting continuous improvement and targeted learning.

