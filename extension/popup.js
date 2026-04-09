document.getElementById('startBtn').onclick = () => {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        const tab = tabs[0];
        if (tab && tab.url && tab.url.includes("meet.google.com")) {
            chrome.tabs.sendMessage(tab.id, { action: "start" }, (response) => {
                if (chrome.runtime.lastError) {
                    document.getElementById('status').innerText = "GMeet tab not ready. Please refresh.";
                    console.warn("MIKIO: Content script not found", chrome.runtime.lastError);
                    return;
                }
                if (response && response.status === "started") {
                    document.getElementById('status').innerText = "Monitoring...";
                    // Start audio capture in background
                    chrome.runtime.sendMessage({ action: "startCapture" });
                }
            });
        } else {
            document.getElementById('status').innerText = "Please open Google Meet.";
        }
    });
};

document.getElementById('stopBtn').onclick = () => {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        const tab = tabs[0];
        if (!tab || !tab.id) return;

        chrome.tabs.sendMessage(tab.id, { action: "stop" }, (response) => {
            if (chrome.runtime.lastError) {
                 document.getElementById('status').innerText = "Error: Tab closed or shifted.";
                 return;
            }
            document.getElementById('status').innerText = "Stopping & Syncing...";
            
            // Stop audio capture
            chrome.runtime.sendMessage({ action: "stopCapture" });
            
            // Get audio data and send to server via background script
            setTimeout(() => {
                chrome.runtime.sendMessage({ action: "getAudio" }, (audioResponse) => {
                    if (chrome.runtime.lastError) return;
                    if (audioResponse && audioResponse.audio) {
                        const sessId = Date.now().toString();
                        
                        chrome.runtime.sendMessage({ 
                            action: "endSession", 
                            sessionId: sessId, 
                            audio: audioResponse.audio 
                        }, (syncRes) => {
                            if (chrome.runtime.lastError) return;
                            if (syncRes && syncRes.status === "synced") {
                                document.getElementById('status').innerText = "MOM Synced! Check Dashboard.";
                            } else {
                                document.getElementById('status').innerText = "Sync failed. See console.";
                            }
                        });
                    }
                });
            }, 1000);
        });
    });
};
