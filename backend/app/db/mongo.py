from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "speech_therapy"

client = AsyncIOMotorClient(MONGO_URI)
db = client[DB_NAME]
