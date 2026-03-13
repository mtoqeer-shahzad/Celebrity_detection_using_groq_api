from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.utils.image_handler import process_image
from app.utils.celebrity_detection import CelebrityDetector
from app.utils.qa_answer import QAEngine
from dotenv import load_dotenv  # ✅ Add
import base64
import uvicorn

load_dotenv()  # ✅ Add

# ── App Setup ─────────────────────────────────────────
app = FastAPI(
    title="Celebrity Detector API",
    description="Face detect + Celebrity identify + Q&A",
    version="1.0"
)

# ── CORS ──────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Objects ───────────────────────────────────────────
celebrity_detector = CelebrityDetector()
qa_engine          = QAEngine()

# ── Health Check ──────────────────────────────────────
@app.get("/")
def health_check():
    return {
        "status":  "running",
        "version": "1.0",
       
    }

# ── Celebrity Detect ──────────────────────────────────
@app.post("/detect")
async def detect_celebrity(
    image: UploadFile = File(...)
):
    if not image.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Sirf image file upload karo!"
        )

    try:
        img_bytes, face_box = await process_image(image)  # ✅ await add kiya

        if face_box is None:
            raise HTTPException(
                status_code=404,
                detail="No face detected. Please try another image"
            )

        player_info, player_name = celebrity_detector.identify(img_bytes)

        result_img_data = base64.b64encode(img_bytes).decode()

        return {
            "status":          "success",
            "player_name":     player_name,
            "player_info":     player_info,
            "result_img_data": result_img_data,
            "face_box": {
                "x": int(face_box[0]),
                "y": int(face_box[1]),
                "w": int(face_box[2]),
                "h": int(face_box[3])
            }
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Question Answer ───────────────────────────────────
@app.post("/ask")
async def ask_question(
    player_name:   str = Form(...),
    user_question: str = Form(...)
):
    if not player_name or not user_question:
        raise HTTPException(
            status_code=400,
            detail="Player name aur question dono zaroori hain!"
        )

    try:
        answer = qa_engine.ask_about_celebrity(
            player_name,
            user_question
        )

        return {
            "status":        "success",
            "player_name":   player_name,
            "user_question": user_question,
            "answer":        answer
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Run ───────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run(
        "app.app:app",  # ✅ Fixed
        host="0.0.0.0",
        port=8000,
        reload=True
    )