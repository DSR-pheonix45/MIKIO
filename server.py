import os
import google.generativeai as genai
import json
import base64
import time
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load .env file
load_dotenv()

app = FastAPI()

# Allow CORS for Chrome Extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure captures directory exists
os.makedirs("captures", exist_ok=True)

# Mount captures folder to serve images via URL
app.mount("/captures", StaticFiles(directory="captures"), name="captures")

# Store attention data in-memory
sessions = {}

class Participation(BaseModel):
    name: str
    attentive: bool
    expression: str
    score: float
    image: Optional[str] = None

class Report(BaseModel):
    sessionId: str
    timestamp: int
    participants: List[Participation]

@app.post("/report")
async def report(data: Report):
    sid = data.sessionId
    if sid not in sessions:
        sessions[sid] = {"history": [], "summary": None, "scores": {}}
    
    # Store history
    curr_time = time.strftime("%H:%M:%S")
    sessions[sid]["history"].append({
        "timestamp": data.timestamp,
        "time_str": curr_time,
        "participants": [p.dict() for p in data.participants]
    })
    
    # Update aggregate scores and track distractions
    for p in data.participants:
        if p.name not in sessions[sid]["scores"]:
            sessions[sid]["scores"][p.name] = {
                "attentive_hits": 0, 
                "total_hits": 0, 
                "expressions": {},
                "distractions": [] # Stores {"time": str, "img": str}
            }
        
        scores_obj = sessions[sid]["scores"][p.name]
        scores_obj["total_hits"] += 1
        
        if p.attentive:
            scores_obj["attentive_hits"] += 1
        else:
            # Record the timestamp and image of the distraction
            # Limit to 10 photos per person in a session to save memory
            if len(scores_obj["distractions"]) < 10:
                image_url = None
                if p.image and p.image.startswith("data:image"):
                    try:
                        # Decode and save the image
                        header, encoded = p.image.split(",", 1)
                        img_bytes = base64.b64decode(encoded)
                        filename = f"{sid}_{p.name}_{data.timestamp}.jpg".replace(" ", "_").replace(":", "-")
                        filepath = os.path.join("captures", filename)
                        with open(filepath, "wb") as f:
                            f.write(img_bytes)
                        image_url = f"http://localhost:8000/captures/{filename}"
                    except Exception as e:
                        print(f"MIKIO: Failed to save image: {e}")

                scores_obj["distractions"].append({
                    "time": curr_time,
                    "img": image_url # Store URL instead of base64
                })
        
        scores_obj["expressions"][p.expression] = scores_obj["expressions"].get(p.expression, 0) + 1

    return {"status": "ok"}

@app.get("/scores/{sessionId}")
async def get_scores(sessionId: str):
    if sessionId not in sessions:
        sessions[sessionId] = {"history": [], "summary": None, "scores": {}}
    
    # 🕵️ Scan disk for images belonging to this session
    # This ensures "captured" photos show up even after server restart
    if os.path.exists("captures"):
        for filename in os.listdir("captures"):
            if filename.startswith(sessionId) and filename.endswith(".jpg"):
                # Filename scheme: {sessionId}_{name}_{timestamp}.jpg
                parts = filename[:-4].split("_")
                if len(parts) >= 3:
                    p_name = parts[1].replace("-", " ") 
                    img_url = f"http://localhost:8000/captures/{filename}"
                    
                    if p_name not in sessions[sessionId]["scores"]:
                        sessions[sessionId]["scores"][p_name] = {
                            "attentive_hits": 100, # Assume 100% if we only have archived photos
                            "total_hits": 100, 
                            "expressions": {},
                            "distractions": []
                        }
                    
                    # Avoid duplicates
                    score_obj = sessions[sessionId]["scores"][p_name]
                    if not any(d['img'] == img_url for d in score_obj["distractions"]):
                        # Try to extract a readable time if possible
                        # For simplicity, we just use "Captured"
                        score_obj["distractions"].append({
                            "time": "Captured",
                            "img": img_url
                        })

    final_scores = {}
    for name, data in sessions[sessionId]["scores"].items():
        attention_percent = (data["attentive_hits"] / data["total_hits"]) * 100
        # Determine dominant expression
        dominant_expr = max(data["expressions"], key=data["expressions"].get) if data["expressions"] else "none"
        
        final_scores[name] = {
            "score": round(attention_percent, 2),
            "dominant_expression": dominant_expr,
            "total_time": data["total_hits"] * 3,
            "distractions": data["distractions"]
        }
    
    return final_scores

@app.post("/end/{sessionId}")
async def end_session(sessionId: str, audio_data: dict = None):
    # This would be where we process audio for MOM
    # audio_data expects {"audio": "data:audio/webm;base64,... "}
    
    if sessionId not in sessions:
        return {"error": "Session not found"}
    
    # Placeholder for Gemini MOM generation
    apiKey = os.getenv("GEMINI_API_KEY")
    if apiKey and audio_data:
        try:
            genai.configure(api_key=apiKey)
            # Try multiple model IDs to find the one available
            model_ids = ['gemini-1.5-flash-latest', 'gemini-1.5-flash', 'gemini-pro']
            model = None
            for m_id in model_ids:
                try:
                    model = genai.GenerativeModel(m_id)
                    break 
                except:
                    continue
            
            if not model:
                sessions[sessionId]["summary"] = "Could not find any available Gemini models."
                return
            
            # Save audio briefly to send to API
            audio_content = base64.b64decode(audio_data["audio"].split(",")[1])
            with open("temp_meeting.webm", "wb") as f:
                f.write(audio_content)
            
            # Upload to Gemini (Simplified)
            # In a real app, use the File API of Gemini
            # For this MVP, we provide the audio as part of the prompt or multi-modal input
            # Actually, Gemini 1.5 Flash supports audio directly
            
            # Let's use a simpler prompt for this step
            response = model.generate_content([
                "Generate a detailed summary (Minutes of Meeting) and clear tasks/deadlines from this audio.",
                {"mime_type": "audio/webm", "data": audio_content}
            ])
            sessions[sessionId]["summary"] = response.text
        except Exception as e:
            sessions[sessionId]["summary"] = f"MOM generation failed: {str(e)}"
    else:
        sessions[sessionId]["summary"] = "No audio data provided or API KEY missing."

@app.post("/ask")
async def ask_doubt(data: dict):
    # data expects {"question": "...", "sessionId": "..."}
    question = data.get("question")
    if not question:
        return {"error": "No question provided"}
    
    # Try Groq First (if key exists) for speed and reliability in this region
    groqKey = os.getenv("GROQ_API_KEY")
    if groqKey and groqKey != "your_groq_key_here":
        try:
            import requests
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {groqKey}",
                "Content-Type": "application/json"
            }
            groq_models = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768"]
            for g_model in groq_models:
                payload = {
                    "model": g_model,
                    "messages": [
                        {"role": "system", "content": "You are a helpful AI lecture assistant for Google Meet."},
                        {"role": "user", "content": f"Help me with this doubt from my lecture: {question}"}
                    ]
                }
                res = requests.post(url, headers=headers, json=payload, timeout=10)
                if res.status_code == 200:
                    answer = res.json()['choices'][0]['message']['content']
                    return {"answer": answer}
                else:
                    print(f"MIKIO: Groq model {g_model} failed with status {res.status_code}")
                    continue
        except Exception as e:
            print(f"MIKIO: Groq attempt failed: {str(e)}")

    # Fallback to Gemini if Groq is not available or failed
    apiKey = os.getenv("GEMINI_API_KEY")
    if apiKey:
        try:
            genai.configure(api_key=apiKey)
            model_ids = ['gemini-1.5-flash-latest', 'gemini-1.5-flash', 'gemini-pro', 'gemini-1.0-pro']
            for m_id in model_ids:
                try:
                    model = genai.GenerativeModel(m_id)
                    response = model.generate_content(f"Help with this doubt: {question}")
                    if response:
                        return {"answer": response.text}
                except:
                    continue
            return {"error": "All AI models (Groq/Gemini) failed. check API keys."}
        except Exception as e:
            return {"error": f"AI Assistant failed: {str(e)}"}
    else:
        return {"error": "No API Keys (Groq or Gemini) found on server."}

@app.get("/sessions")
async def list_sessions():
    return list(sessions.keys())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
