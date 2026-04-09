let mediaRecorder;
let audioChunks = [];

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "startCapture") {
        startRecording(sender.tab.id);
    } else if (request.action === "stopCapture") {
        stopRecording();
    } else if (request.action === "reportData") {
        // Forward real-time attention data to local server
        fetch('http://localhost:8000/report', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(request.data)
        }).catch(err => console.error("MIKIO: Backend report failed", err));
    } else if (request.action === "endSession") {
        // Forward end session with audio to local server
        fetch(`http://localhost:8000/end/${request.sessionId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ audio: request.audio })
        }).then(res => res.json()).then(data => {
            sendResponse({ status: "synced", data: data });
        }).catch(err => {
            console.error("MIKIO: Backend sync failed", err);
            sendResponse({ status: "failed", error: err.message });
        });
        return true; // Keep channel open for async response
    }
});

function startRecording(tabId) {
    chrome.tabCapture.capture({ audio: true, video: false }, (stream) => {
        if (!stream) {
            console.error("Tab capture failed", chrome.runtime.lastError);
            return;
        }

        // We need to keep the audio playing in the tab too
        const audioContext = new AudioContext();
        const source = audioContext.createMediaStreamSource(stream);
        source.connect(audioContext.destination);

        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                audioChunks.push(event.data);
            }
        };

        mediaRecorder.start();
        console.log("Audio recording started.");
    });
}

function stopRecording() {
    if (mediaRecorder) {
        mediaRecorder.stop();
        console.log("Audio recording stopped.");
    }
}
