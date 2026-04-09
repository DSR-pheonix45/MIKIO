const MODELS_URL = chrome.runtime.getURL('/models');
let isTracking = false;
let sessionId = null;

// Initialize face-api
async function initModels() {
    console.log("MIKIO: Loading models from", MODELS_URL);
    await faceapi.nets.tinyFaceDetector.loadFromUri(MODELS_URL);
    await faceapi.nets.faceExpressionNet.loadFromUri(MODELS_URL);
    console.log("MIKIO: Models loaded.");
}

async function startTracking() {
    if (isTracking) return;
    isTracking = true;
    sessionId = Date.now().toString();
    const orb = document.getElementById('mikio-orb');
    if (orb) orb.classList.add('tracking');
    console.log("MIKIO: Tracking started - Session", sessionId);
    trackLoop();
}

function stopTracking() {
    isTracking = false;
    const orb = document.getElementById('mikio-orb');
    if (orb) orb.classList.remove('tracking');
    console.log("MIKIO: Tracking stopped.");
}

async function trackLoop() {
    if (!isTracking) return;

    const participants = getParticipants();
    const data = [];

    for (const p of participants) {
        if (p.video && p.video.readyState === 4 && !p.video.paused) {
            try {
                const detections = await faceapi.detectSingleFace(p.video, new faceapi.TinyFaceDetectorOptions({ inputSize: 224, scoreThreshold: 0.7 })).withFaceExpressions();
                
                if (detections) {
                    const topExpression = Object.entries(detections.expressions).reduce((a, b) => a[1] > b[1] ? a : b);
                    data.push({
                        name: p.name,
                        attentive: true,
                        expression: topExpression[0],
                        score: topExpression[1],
                        image: null
                    });
                } else {
                    // Distracted - Capture Photo
                    const photo = captureFrame(p.video);
                    data.push({
                        name: p.name,
                        attentive: false,
                        expression: 'none',
                        score: 0,
                        image: photo
                    });
                }
            } catch (e) {
                console.warn("MIKIO: Error processing video for", p.name, e);
            }
        }
    }

    if (data.length > 0) {
        sendData(data);
    }

    setTimeout(trackLoop, 3000); // Track every 3 seconds
}

function captureFrame(video) {
    try {
        const canvas = document.createElement('canvas');
        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 480;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        return canvas.toDataURL('image/jpeg', 0.5); // 0.5 quality to keep payload small
    } catch (e) {
        console.error("MIKIO: Capture failed", e);
        return null;
    }
}

function getParticipants() {
    // Current GMeet selectors for participant tiles
    const videoTiles = document.querySelectorAll('div[data-participant-id]');
    const results = [];

    videoTiles.forEach(tile => {
        const video = tile.querySelector('video');
        
        // Try multiple selectors for the name
        // 1. Participant name in grid (jsname="Aea6qb")
        // 2. Fallback class name (Z36pPe)
        // 3. Aria-label from video or parent
        // 4. Text content from the bottom label
        const nameEl = tile.querySelector('[jsname="Aea6qb"]') || 
                       tile.querySelector('.Z36pPe') || 
                       tile.querySelector('.YTbox');
                       
        let name = 'Unknown';
        if (nameEl) {
            name = nameEl.innerText.trim().split('\n')[0]; // Take only the first line/name
        } else if (video && video.getAttribute('aria-label')) {
            name = video.getAttribute('aria-label');
        }

        if (video) {
            // Clean up name (GMeet often appends " (You)" or "(Presentation)")
            name = name.replace(' (You)', '').replace(' (Presentation)', '').trim();
            results.push({ name, video });
        }
    });

    // If no tiles found, try simple video search
    if (results.length === 0) {
        document.querySelectorAll('video').forEach((v, i) => {
            const name = v.getAttribute('aria-label') || `Participant ${i+1}`;
            results.push({ name, video: v });
        });
    }

    return results;
}

function sendData(attentionData) {
    const payload = {
        sessionId: sessionId,
        timestamp: Date.now(),
        participants: attentionData
    };
    chrome.runtime.sendMessage({ action: "reportData", data: payload });
}

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "start") {
        startTracking();
        sendResponse({ status: "started" });
    } else if (request.action === "stop") {
        stopTracking();
        sendResponse({ status: "stopped" });
    }
});

// --- MIKIO V2: UI INJECTION ---
function injectUI() {
    if (document.getElementById('mikio-orb')) return;

    // Create Orb
    const orb = document.createElement('div');
    orb.id = 'mikio-orb';
    orb.innerHTML = `<span style="font-size: 24px; color: white;">✨</span>`;
    document.body.appendChild(orb);

    // Create Chat Window
    const chat = document.createElement('div');
    chat.id = 'mikio-chat';
    chat.innerHTML = `
        <div id="mikio-chat-header">
            <span>MIKIO Assistant</span>
            <span id="mikio-close-chat" style="cursor:pointer;">✕</span>
        </div>
        <div id="mikio-chat-messages">
            <div class="mikio-msg ai-msg">Hello! I'm here to help you with your lecture. Ask me anything!</div>
        </div>
        <div id="mikio-chat-input-area">
            <input type="text" id="mikio-chat-input" placeholder="Ask a doubt...">
            <button id="mikio-send-btn">➔</button>
        </div>
    `;
    document.body.appendChild(chat);

    // Orb Click
    orb.onclick = () => {
        const isVisible = chat.style.display === 'flex';
        chat.style.display = isVisible ? 'none' : 'flex';
    };

    // Close Chat
    document.getElementById('mikio-close-chat').onclick = () => {
        chat.style.display = 'none';
    };

    // Send Message Logic
    const sendBtn = document.getElementById('mikio-send-btn');
    const input = document.getElementById('mikio-chat-input');
    const msgArea = document.getElementById('mikio-chat-messages');

    const sendMessage = async () => {
        const text = input.value.trim();
        if (!text) return;

        // Add user msg
        const userDiv = document.createElement('div');
        userDiv.className = 'mikio-msg user-msg';
        userDiv.innerText = text;
        msgArea.appendChild(userDiv);
        input.value = '';
        msgArea.scrollTop = msgArea.scrollHeight;

        // Loading indicator
        const aiDiv = document.createElement('div');
        aiDiv.className = 'mikio-msg ai-msg';
        aiDiv.innerText = 'Thinking...';
        msgArea.appendChild(aiDiv);

        // Fetch from backend
        try {
            const response = await fetch('http://localhost:8000/ask', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question: text, sessionId: sessionId })
            });
            const data = await response.json();
            aiDiv.innerText = data.answer || data.error || "Sorry, I couldn't process that.";
        } catch (e) {
            aiDiv.innerText = "Error: Backend unreachable. Make sure server.py is running.";
        }
        msgArea.scrollTop = msgArea.scrollHeight;
    };

    sendBtn.onclick = sendMessage;
    input.onkeypress = (e) => { if (e.key === 'Enter') sendMessage(); };

    // Auto-hide when presenting (Stealth Mode)
    setInterval(() => {
        const isPresenting = !!(document.querySelector('[jsname="V67SHe"]') || 
                               document.querySelector('[jsname="NtoGfe"]') ||
                               document.body.innerText.includes("You are presenting"));
        
        if (isPresenting) {
            orb.style.display = 'none';
            chat.style.display = 'none';
        } else {
            orb.style.display = 'flex';
        }
    }, 5000);

    // Manual Toggle Shortcut: Alt + M
    window.addEventListener('keydown', (e) => {
        if (e.altKey && e.key.toLowerCase() === 'm') {
            const isVisible = orb.style.display !== 'none';
            orb.style.display = isVisible ? 'none' : 'flex';
            if (isVisible) chat.style.display = 'none';
        }
    });
}

initModels();
injectUI();
