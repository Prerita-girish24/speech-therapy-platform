## Backend Overview

This backend provides APIs for:
- User authentication
- Audio assessment uploads
- AI scoring integration
- Progress tracking

### Tech Stack
- FastAPI
- MongoDB Atlas
- Groq LLM (recommendations)
- Async I/O

### API Flow
1. User uploads audio + sentence
2. Backend stores audio
3. AI pipeline scores pronunciation
4. Results stored in MongoDB
5. Progress APIs aggregate results
