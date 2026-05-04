import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    VIDEOS_DIR = "data/videos"
    RESULTS_DIR = "data/results"
    MAX_VIDEO_SIZE = 500 * 1024 * 1024  # 500MB
    
    def __init__(self):
        os.makedirs(self.VIDEOS_DIR, exist_ok=True)
        os.makedirs(self.RESULTS_DIR, exist_ok=True)

settings = Settings()