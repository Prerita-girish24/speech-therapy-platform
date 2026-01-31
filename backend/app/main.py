from fastapi import FastAPI
from app.api import auth, assessment, progress
from app.core.database import db
from app.ai import recommendations

app = FastAPI(title="Speech Therapy Backend")

# ✅ NO prefix here
app.include_router(auth.router)
app.include_router(assessment.router)
app.include_router(progress.router)
app.include_router(
    recommendations.router,
    prefix="/ai",
    tags=["AI"]
)

@app.get("/")
async def root():
    collections = await db.list_collection_names()
    return {
        "status": "Backend running 🚀",
        "collections": collections
    }
