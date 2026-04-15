"""
Configuration loader for the RAG feedback system.
Loads environment variables and provides easy access to settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Central configuration class for the RAG system."""
    
    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent
    DATA_DIR = PROJECT_ROOT / "data"
    RAW_DATA_DIR = DATA_DIR / "raw"
    PROCESSED_DATA_DIR = DATA_DIR / "processed"
    EMBEDDINGS_DIR = DATA_DIR / "embeddings"
    CONFIG_DIR = PROJECT_ROOT / "config"
    
    # Create directories if they don't exist
    for dir_path in [RAW_DATA_DIR, PROCESSED_DATA_DIR, EMBEDDINGS_DIR]:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    OPENAI_EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-ada-002")
    
    # Reddit API Configuration
    REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
    REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
    REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "feedback-rag-system/1.0")
    
    # Data Collection Settings
    MAX_REVIEWS_PER_APP = int(os.getenv("MAX_REVIEWS_PER_APP", "10000"))
    SCRAPING_DELAY_SECONDS = float(os.getenv("SCRAPING_DELAY_SECONDS", "1"))
    
    # Vector Database Settings
    VECTOR_DB_TYPE = os.getenv("VECTOR_DB_TYPE", "faiss")
    EMBEDDING_DIMENSION = int(os.getenv("EMBEDDING_DIMENSION", "1536"))
    FAISS_INDEX_PATH = EMBEDDINGS_DIR / "faiss_index"
    
    # Retrieval Settings
    TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "20"))
    RERANK_TOP_N = int(os.getenv("RERANK_TOP_N", "10"))
    
    # Generation Settings
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1000"))
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.3"))
    SYSTEM_PROMPT_PATH = CONFIG_DIR / "system_prompt.txt"
    
    # Supported apps and platforms
    SUPPORTED_APPS = {
        "spotify": {
            "ios_id": "324684580",
            "android_id": "com.spotify.music",
            "name": "Spotify"
        },
        "notion": {
            "ios_id": "1232780281",
            "android_id": "notion.id",
            "name": "Notion"
        },
        "uber": {
            "ios_id": "368677368",
            "android_id": "com.ubercab",
            "name": "Uber"
        }
    }
    
    @classmethod
    def validate(cls):
        """Validate that required configuration is present."""
        errors = []
        
        if not cls.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY is not set in .env file")
        
        if errors:
            raise ValueError("Configuration errors:\n" + "\n".join(f"- {e}" for e in errors))
    
    @classmethod
    def get_data_path(cls, company: str, data_type: str = "raw") -> Path:
        """
        Get the data file path for a specific company.
        
        Args:
            company: Company name (spotify, notion, uber)
            data_type: Type of data (raw, processed, embeddings)
        
        Returns:
            Path to the data file
        """
        if data_type == "raw":
            return cls.RAW_DATA_DIR / f"{company}_reviews.csv"
        elif data_type == "processed":
            return cls.PROCESSED_DATA_DIR / f"{company}_processed.pkl"
        elif data_type == "embeddings":
            return cls.EMBEDDINGS_DIR / f"{company}_embeddings.pkl"
        else:
            raise ValueError(f"Unknown data_type: {data_type}")


# Validate configuration on import
try:
    Config.validate()
except ValueError as e:
    print(f"⚠️  Configuration Warning: {e}")
    print("Please create a .env file with your OpenAI API key.")
