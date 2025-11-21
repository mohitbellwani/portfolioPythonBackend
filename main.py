from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pymongo import MongoClient, errors
import uvicorn
import logging

# --- Logging Configuration ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# --- App Configuration ---
app = FastAPI(
    title="Portfolio Backend",
    description="API for fetching Portfolio Data from MongoDB",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Database Configuration ---
# In a production app, these should be in a .env file
MONGO_URI = "mongodb+srv://bellwanimohit:Bm%4000786@mohitbellwanilearning.yl2xnvb.mongodb.net/"
DB_NAME = "PortfolioDatabase"
COLLECTION_NAME = "PortfolioProfileData"

def get_database_collection():
    """Attempts to connect to MongoDB and returns the collection object."""
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        # Ping to verify connection
        client.admin.command('ping')
        logger.info("✅ Successfully connected to MongoDB!")
        return client[DB_NAME][COLLECTION_NAME]
    except errors.ServerSelectionTimeoutError:
        logger.error("❌ Could not connect to MongoDB: Connection timed out.")
        return None
    except Exception as e:
        logger.error(f"❌ Unexpected connection error: {e}")
        return None

# Initialize DB connection on startup
profile_data = get_database_collection()

# --- Routes ---

@app.get("/", tags=["Health Check"])
def home():
    """Root endpoint to check if the server is running."""
    return {
        "status": "online",
        "message": "Backend is running smoothly.",
        "documentation": "/docs"
    }

@app.get("/PortfolioData", tags=["Projects"])
def get_projects():
    """Fetches all portfolio projects from the database."""
    if profile_data is None:
        logger.critical("Database connection is down.")
        raise HTTPException(status_code=503, detail="Database connection unavailable")

    try:
        projects = []
        # Fetch all documents
        for document in profile_data.find():
            # Convert ObjectId to string for JSON serialization
            document['_id'] = str(document['_id'])
            projects.append(document)
        
        if not projects:
            logger.warning("Request successful, but collection is empty.")
            return JSONResponse(content={"message": "No data found", "data": []})
        
        logger.info(f"Successfully returned {len(projects)} projects.")
        return JSONResponse(content=projects)

    except Exception as e:
        logger.error(f"Error during data fetch: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)