import os
import json
from datetime import datetime
from config import settings

class Storage:
    @staticmethod
    def save_video(video_data: bytes, session_id: str) -> str:
        """Save video file and return path"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{session_id}_{timestamp}.mp4"
        filepath = os.path.join(settings.VIDEOS_DIR, filename)
        
        with open(filepath, 'wb') as f:
            f.write(video_data)
        
        print(f"💾 Video saved: {filepath}")
        return filepath
    
    @staticmethod
    def save_results(session_id: str, results: dict) -> str:
        """Save analysis results as JSON"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{session_id}_{timestamp}_results.json"
        filepath = os.path.join(settings.RESULTS_DIR, filename)
        
        results['timestamp'] = timestamp
        results['session_id'] = session_id
        
        with open(filepath, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"💾 Results saved: {filepath}")
        return filepath
    
    @staticmethod
    def get_results(session_id: str) -> dict:
        """Get latest results for session"""
        try:
            results_files = [f for f in os.listdir(settings.RESULTS_DIR) 
                            if f.startswith(session_id)]
            
            if not results_files:
                return None
            
            latest_file = sorted(results_files)[-1]
            filepath = os.path.join(settings.RESULTS_DIR, latest_file)
            
            with open(filepath, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Error getting results: {e}")
            return None