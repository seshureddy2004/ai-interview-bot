from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uuid
import os
from pathlib import Path
import asyncio

from config import settings
from storage import Storage
from mediapipe_processor import MediaPipeProcessor
from ai_analyzer import AIAnalyzer

# Initialize FastAPI
app = FastAPI(title="AI Interview Assistant")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get absolute paths
BASE_DIR = Path(__file__).parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

print(f"\n{'='*70}")
print(f"📁 PATHS:")
print(f"   BASE_DIR: {BASE_DIR.absolute()}")
print(f"   FRONTEND_DIR: {FRONTEND_DIR.absolute()}")
print(f"   Exists: {FRONTEND_DIR.exists()}")
if FRONTEND_DIR.exists():
    print(f"   Files: {list(FRONTEND_DIR.glob('*'))}")
print(f"{'='*70}\n")

# Mount static files (CSS, JS, etc.)
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

# Initialize components
processor = MediaPipeProcessor()
analyzer = AIAnalyzer()

# ============================================
# HTML ROUTES
# ============================================

@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve home page"""
    try:
        html_file = FRONTEND_DIR / "index.html"
        if not html_file.exists():
            return f"<h1>❌ File not found: {html_file}</h1>"
        
        content = html_file.read_text(encoding="utf-8")
        print(f"✅ Serving index.html")
        return content
    except Exception as e:
        print(f"❌ Error: {e}")
        return f"<h1>Error: {str(e)}</h1>"

@app.get("/explore", response_class=HTMLResponse)
async def explore():
    """Serve explore page"""
    try:
        html_file = FRONTEND_DIR / "explore.html"
        if not html_file.exists():
            return f"<h1>❌ File not found: {html_file}</h1>"
        
        content = html_file.read_text(encoding="utf-8")
        print(f"✅ Serving explore.html")
        return content
    except Exception as e:
        print(f"❌ Error: {e}")
        return f"<h1>Error: {str(e)}</h1>"

@app.get("/interview", response_class=HTMLResponse)
async def interview():
    """Serve interview page"""
    try:
        html_file = FRONTEND_DIR / "interview.html"
        if not html_file.exists():
            return f"<h1>❌ File not found: {html_file}</h1>"
        
        content = html_file.read_text(encoding="utf-8")
        print(f"✅ Serving interview.html")
        return content
    except Exception as e:
        print(f"❌ Error: {e}")
        return f"<h1>Error: {str(e)}</h1>"

# ============================================
# API ROUTES
# ============================================

@app.post("/api/upload-video")
async def upload_video(file: UploadFile = File(...)):
    """Upload and process video"""
    try:
        session_id = str(uuid.uuid4())[:8]
        
        # Save video
        contents = await file.read()
        video_path = Storage.save_video(contents, session_id)
        
        print(f"\n{'='*70}")
        print(f"📥 VIDEO UPLOADED")
        print(f"   Session: {session_id}")
        print(f"   File: {file.filename}")
        print(f"   Size: {len(contents) / (1024*1024):.2f} MB")
        print(f"{'='*70}\n")
        
        # Step 1: Process video
        print(f"🎬 Processing video...")
        frame_data = processor.process_video(video_path)
        print(f"✅ Extracted {len(frame_data)} frames\n")
        
        # Step 2: Analyze gestures
        print(f"📊 Analyzing gestures...")
        gesture_analysis = processor.analyze_gestures(frame_data)
        print(f"✅ Gesture analysis complete\n")
        
        # Step 3: Get AI analysis
        print(f"🤖 Getting AI evaluation...")
        ai_analysis = analyzer.analyze_performance(gesture_analysis)
        print(f"✅ AI evaluation complete\n")
        
        # Step 4: Create and save report
        print(f"📄 Generating report...")
        report = {
            'session_id': session_id,
            'total_frames': len(frame_data),
            'gesture_analysis': gesture_analysis,
            'ai_analysis': ai_analysis,
            'status': 'completed'
        }
        Storage.save_results(session_id, report)
        print(f"✅ Report saved\n")
        
        print(f"{'='*70}")
        print(f"✅ COMPLETED: {session_id}")
        print(f"{'='*70}\n")
        
        return {
            "session_id": session_id,
            "video_path": video_path,
            "status": "processing_complete",
            "report": report
        }
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/results/{session_id}")
async def get_results(session_id: str):
    """Get analysis results"""
    try:
        results = Storage.get_results(session_id)
        if not results:
            raise HTTPException(status_code=404, detail="Results not found")
        return results
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "service": "AI Interview Assistant",
        "version": "1.0.0"
    }

# ============================================
# STARTUP
# ============================================

if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*70)
    print("🚀 AI INTERVIEW ASSISTANT - STARTING")
    print("="*70)
    print(f"📍 Main: http://localhost:8000")
    print(f"📍 Home: http://localhost:8000/")
    print(f"📍 Explore: http://localhost:8000/explore")
    print(f"📍 Interview: http://localhost:8000/interview")
    print(f"📍 API Docs: http://localhost:8000/docs")
    print(f"📍 Health: http://localhost:8000/api/health")
    print("="*70 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)