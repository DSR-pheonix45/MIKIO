🚀 PROJECT: AI Lecture Companion (1-Night MVP)
🧭 OVERALL EXECUTION STRATEGY
Build independent modules first
Then connect them via Streamlit UI
Avoid parallel complexity
🧱 STAGE 0: Environment Setup (30–45 mins)
🎯 Goal:

Working Python environment with all dependencies

⚙️ Tasks:
Create project folder
Install dependencies:
pip install streamlit openai-whisper transformers torch opencv-python
📦 Output:
requirements.txt
Clean working environment
🧱 STAGE 1: Audio → Text (Core Engine)
🎯 Goal:

Convert lecture audio into transcript

⚙️ Tasks:
Load Whisper model (base)
Accept .mp3/.wav input
Transcribe audio
📥 Input:
Audio file
📤 Output:
Raw transcript text
📁 File:

transcription.py

🧱 STAGE 2: Notes Generator
🎯 Goal:

Convert transcript → structured summary

⚙️ Tasks:
Use HuggingFace summarizer
Handle long text (chunk if needed)
📥 Input:
Transcript text
📤 Output:
Clean summarized notes
📁 File:

notes.py

🧱 STAGE 3: Task Extraction (🔥 Highlight Feature)
🎯 Goal:

Detect assignments, deadlines, homework

⚙️ Tasks:
Regex + keyword detection
Patterns:
“submit by…”
“assignment…”
“deadline…”
📥 Input:
Transcript text
📤 Output:
List of tasks
📁 File:

tasks.py

🧱 STAGE 4: Focus Tracker (Camera Module)
🎯 Goal:

Detect user attention via webcam

⚙️ Tasks:
Open webcam (OpenCV)
Detect face using Haar Cascade
Track:
face present → focused
no face → distracted
Compute focus %
📥 Input:
Live webcam feed
📤 Output:
Focus score (%)
Real-time status
📁 File:

focus_tracker.py

🧱 STAGE 5: UI Integration (Streamlit)
🎯 Goal:

Single interface to run everything

⚙️ Tasks:
Upload audio file
Display:
Transcript
Notes
Tasks
Button:
“Start Focus Tracker”
📥 Input:
User interaction
📤 Output:
Visual dashboard
📁 File:

app.py

🧱 STAGE 6: Integration Layer
🎯 Goal:

Connect all modules cleanly

⚙️ Tasks:
Import functions:
transcribe()
summarize()
extract_tasks()

Ensure sequential flow:

Audio → Transcript → Notes + Tasks
📤 Output:
Fully working pipeline
🧱 STAGE 7: Testing + Demo Prep (IMPORTANT)
🎯 Goal:

Make demo smooth (no crashes)

⚙️ Tasks:
Test with small audio file
Check:
Empty task case
Long transcript handling
Add:
“Processing…” message
🧱 STAGE 8: Polish (30 mins max)
🎯 Goal:

Make it look impressive

⚙️ Tasks:
Add emojis/icons
Section headings
Clean spacing
📂 FINAL PROJECT STRUCTURE
AI-Lecture-Companion/
│
├── app.py
├── transcription.py
├── notes.py
├── tasks.py
├── focus_tracker.py
├── requirements.txt
└── sample_audio/
⚡ EXECUTION ORDER (CRITICAL)
Transcription ✅
Notes ✅
Tasks ✅
Focus Tracker ✅
UI Integration ✅

👉 Don’t jump randomly—this saves HOURS.

🎯 SUCCESS CRITERIA (for submission)

Your project is DONE if:

✅ Audio → text works
✅ Summary generates
✅ Tasks detected
✅ Camera detects face
✅ UI runs without crash