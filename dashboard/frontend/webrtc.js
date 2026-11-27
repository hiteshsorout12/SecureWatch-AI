// SecureWatch AI
// WebRTC Engine V4
// Clean connection and push-to-talk engine
// ==========================================

"use strict";

// ==========================================
// Global State
// ==========================================

let peer = null;
let sessionId = null;
let localStream = null;
let microphoneTrack = null;
let audioSender = null;
let remoteAudio = null;
let connected = false;
let reconnecting = false;
let webrtcreconnectTimer = null;

// Local recording of the incoming live audio stream, and volume/mute
// state for the hidden <audio> element playing it back.
let audioRecorder = null;
let audioRecordedChunks = [];
let audioRecording = false;
let audioMutedBeforeMute = 1;

// ==========================================
// Configuration
// ==========================================

// Fetched from the backend (see /webrtc/ice-config) instead of
// hardcoded, so this always matches whatever TURN server the backend
// is configured to use - without a TURN server, calls between devices
// on genuinely different networks (e.g. phone on mobile data, laptop
// on home Wi-Fi) commonly fail even though STUN alone works fine when
// both devices happen to be on friendlier networks.
let RTC_CONFIGURATION = {
    iceServers: [
        {
            urls: [
                "stun:stun.l.google.com:19302",
                "stun:stun1.l.google.com:19302"
            ]
        }
    ]
};

let iceConfigLoaded = false;

async function loadIceConfig() {
    if (iceConfigLoaded) {
        return;
    }

    try {
        const response = await fetch(`${window.location.origin}/webrtc/ice-config`, {
            headers: typeof getAuthHeaders === "function" ? getAuthHeaders() : {}
        });

        if (response.ok) {
            const data = await response.json();

            if (data.iceServers && data.iceServers.length) {
                RTC_CONFIGURATION = { iceServers: data.iceServers };
                iceConfigLoaded = true;
                console.log("ICE config loaded:", RTC_CONFIGURATION);
                return;
            }
        }

        console.warn(`Could not load ICE server config (HTTP ${response.status}) - will retry next connection attempt, using STUN-only for now`);

    } catch (e) {
        console.warn("Could not load ICE server config - will retry next connection attempt, using STUN-only for now:", e);
    }
}

// ==========================================
// Safe App Hooks
// ==========================================

function callIfFunction(name, ...args) {
    if (typeof window[name] === "function") {
        window[name](...args);
    }
}

function showSuccess(title, message) {
    callIfFunction("notifySuccess", title, message);
}

function showError(title, message) {
    callIfFunction("notifyError", title, message);
}

// ==========================================
// UI Manager
// ==========================================

function updateBadge(text) {
    const badge = document.getElementById("audioStatus");

    if (!badge) {
        return;
    }

    badge.textContent = text;
}

function updateAudioStatus(state) {
    const badge = document.getElementById("audioStatus");

    if (!badge) {
        return;
    }

    if (state) {
        badge.textContent = "LIVE";
        badge.classList.add("online");
        return;
    }

    badge.textContent = "OFFLINE";
    badge.classList.remove("online");
}

function updateTalkButton(active) {
    const button = document.getElementById("talkButton");

    if (!button) {
        return;
    }

    if (active) {
        button.textContent = "Stop Talking";
        button.classList.add("active");
        return;
    }

    button.textContent = "Talk";
    button.classList.remove("active");
}

function updateButtons() {
    const start = document.getElementById("startListeningBtn");
    const stop = document.getElementById("stopListeningBtn");
    const talk = document.getElementById("talkButton");
    const record = document.getElementById("recordAudioBtn");

    // Issue 5 fix: gate on the actual connection state rather than on
    // whether a peer object merely exists. A peer can exist while still
    // signaling/connecting, and the Talk button shouldn't be usable yet.
    const listening = connected;

    if (start) {
        start.disabled = peer !== null;
    }

    if (stop) {
        stop.disabled = peer === null;
    }

    if (talk) {
        talk.disabled = !listening;
    }

    if (record) {
        record.disabled = !listening;
    }

    // If the connection drops while a recording is in progress, stop it
    // cleanly instead of leaving a dangling MediaRecorder around.
    if (!listening && audioRecording) {
        stopAudioRecording();
    }
}

function refreshUI() {
    updateButtons();
}

// ==========================================
// Audio Manager
// ==========================================

function createRemoteAudio() {
    if (remoteAudio) {
        return;
    }

    remoteAudio = document.createElement("audio");
    remoteAudio.id = "securewatchRemoteAudio";
    remoteAudio.autoplay = true;
    remoteAudio.playsInline = true;
    remoteAudio.controls = false;
    remoteAudio.style.display = "none";

    document.body.appendChild(remoteAudio);
}

function getAudioSender() {
    if (audioSender) {
        return audioSender;
    }

    if (!peer) {
        return null;
    }

    return peer.getSenders().find((sender) => {
        return sender.track && sender.track.kind === "audio";
    }) || null;
}

function setMicrophoneEnabled(enabled) {
    const sender = getAudioSender();

    if (sender && sender.track) {
        sender.track.enabled = enabled;
        microphoneTrack = sender.track;
        return true;
    }

    if (microphoneTrack && microphoneTrack.readyState === "live") {
        microphoneTrack.enabled = enabled;
        return true;
    }

    return false;
}

async function createMicrophone() {
    if (!peer) {
        throw new Error("Peer connection is not ready");
    }

    if (microphoneTrack && microphoneTrack.readyState === "live") {
        const sender = getAudioSender();

        if (sender) {
            await sender.replaceTrack(microphoneTrack);
        } else {
            // Issue 6 fix: use a transceiver instead of addTrack so the
            // connection is set up for sendrecv up front and doesn't need
            // renegotiation later.
            const transceiver = peer.addTransceiver("audio", {
                direction: "sendrecv"
            });

            audioSender = transceiver.sender;
            await audioSender.replaceTrack(microphoneTrack);
        }

        // Push-to-talk state is only ever controlled through
        // startTalking()/stopTalking() (Issue 1).
        stopTalking();
        return;
    }

    console.log("===== PHONE DEBUG =====");
    console.log("User Agent:", navigator.userAgent);
    console.log("Secure:", window.isSecureContext);
    console.log("Protocol:", location.protocol);
    console.log("Host:", location.host);
    console.log("Navigator:", navigator);
    console.log("MediaDevices:", navigator.mediaDevices);
    console.log(
        "getUserMedia:",
        navigator.mediaDevices ? navigator.mediaDevices.getUserMedia : "undefined"
    );

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error("Browser does not support microphone capture");
    }

    localStream = await navigator.mediaDevices.getUserMedia({
        audio: {
            channelCount: 1,
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true
        },
        video: false
    });

    microphoneTrack = localStream.getAudioTracks()[0] || null;

    if (!microphoneTrack) {
        throw new Error("Microphone audio track was not created");
    }

    microphoneTrack.enabled = true;

    // Issue 6 fix: addTransceiver + replaceTrack instead of addTrack.
    // Reuse an existing sender/transceiver if one is already present
    // (e.g. the peer was reused or renegotiated) instead of unconditionally
    // creating a new transceiver every time, which would otherwise leave
    // stale/duplicate transceivers on the connection.
    let sender = getAudioSender();

    if (!sender) {
        const transceiver = peer.addTransceiver("audio", {
            direction: "sendrecv"
        });

        sender = transceiver.sender;
        audioSender = sender;
    }

    await sender.replaceTrack(microphoneTrack);

    // Issue 1 fix: don't flip `enabled` back off inline here. Let
    // stopTalking() be the single place that mutes the track, so
    // push-to-talk state is always managed the same way.
    stopTalking();

    console.log("Microphone ready");
}

function startTalking() {
    if (!connected) {
        showError("Audio", "Start Listening First");
        return;
    }

    if (!setMicrophoneEnabled(true)) {
        showError("Audio", "Microphone not available");
        return;
    }

    updateTalkButton(true);
    console.log("Talking started");
}

function stopTalking() {
    if (!setMicrophoneEnabled(false)) {
        return;
    }

    updateTalkButton(false);
    console.log("Talking stopped");
}

function toggleTalk() {
    if (!microphoneTrack || microphoneTrack.readyState !== "live") {
        showError("Audio", "Microphone not available");
        return;
    }

    if (microphoneTrack.enabled) {
        stopTalking();
        return;
    }

    startTalking();
}

// ==========================================
// Connection Manager
// ==========================================

async function createPeer() {
    if (peer) {
        return;
    }

    await loadIceConfig();

    peer = new RTCPeerConnection(RTC_CONFIGURATION);
    console.log("Creating peer connection");

    registerPeerEvents();
}

function registerPeerEvents() {
    if (!peer) {
        return;
    }

    peer.ontrack = (event) => {
        console.log("Remote audio connected");

        if (remoteAudio && event.streams[0]) {
            remoteAudio.srcObject = event.streams[0];

            // Issue 3 fix: some browsers (particularly mobile) won't
            // start playback on a newly assigned srcObject until play()
            // is explicitly called, even with autoplay set.
            const playPromise = remoteAudio.play();

            if (playPromise && typeof playPromise.catch === "function") {
                playPromise.catch((error) => {
                    console.warn("Autoplay blocked:", error);
                });
            }
        }
    };

    peer.onicecandidate = async (event) => {
        if (!sessionId) {
            return;
        }

        if (!event.candidate) {

            console.log("ICE Gathering Complete");

            return;

        }

        try {
            await fetch(`${API}/webrtc/candidate`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    ...getAuthHeaders()
                },
                body: JSON.stringify({
                    session: sessionId,
                    candidate: event.candidate
                })
            });
        } catch (error) {
            console.error("ICE candidate error", error);
        }
    };

    peer.onconnectionstatechange = () => {
        if (!peer) {
            return;
        }

        console.log("WebRTC:", peer.connectionState);

        switch (peer.connectionState) {
            case "connected":
                connected = true;
                stopTalking();
                reconnecting = false;
                clearReconnectTimer();
                updateAudioStatus(true);
                refreshUI();
                showSuccess("Live Audio", "Connected");
                break;

            case "connecting":
                updateBadge("Connecting...");
                refreshUI();
                break;

            case "failed":
                connected = false;
                updateAudioStatus(false);
                updateTalkButton(false);
                refreshUI();
                reconnect();
                break;

            case "disconnected":
                // Issue 3 fix: "disconnected" is commonly what fires for
                // brief network blips (Wi-Fi handoff, sleep/wake, etc.),
                // not just "failed". Attempt the same reconnect flow here.
                connected = false;
                updateAudioStatus(false);
                updateTalkButton(false);
                refreshUI();
                reconnect();
                break;

            case "closed":
                connected = false;
                updateAudioStatus(false);
                updateTalkButton(false);
                refreshUI();
                break;

            default:
                refreshUI();
                break;
        }
    };

    // Issue 2 fix: connectionState can lag behind what's actually
    // happening at the ICE layer. Watching iceConnectionState directly
    // gives earlier/better diagnostics and a chance to recover if ICE
    // fails even when the overall connection hasn't transitioned yet.
    peer.oniceconnectionstatechange = () => {
        if (!peer) {
            return;
        }

        console.log("ICE:", peer.iceConnectionState);

        if (peer.iceConnectionState === "failed") {
            reconnect();
        }
    };
}

async function requestOffer() {
    if (!peer) {
        throw new Error("Peer connection is not ready");
    }

    const response = await fetch(`${API}/webrtc/offer`, {
        method: "POST",
        headers: getAuthHeaders()
    });

    if (!response.ok) {
        throw new Error(`Offer request failed: ${response.status}`);
    }

    const offer = await response.json();
    sessionId = offer.session;

    await peer.setRemoteDescription(
        new RTCSessionDescription({
            type: offer.type,
            sdp: offer.sdp
        })
    );

    // On this browser, the transceiver we create in createMicrophone()
    // (via addTransceiver(), before the offer arrives) never actually gets
    // matched to the offer's m=audio section. Instead, a *second* audio
    // transceiver gets created internally to bind to it, defaulting to
    // "recvonly" with no track attached -- meaning our own mic, sitting on
    // the first (unused) transceiver, would silently never actually be
    // sent. Rather than depend on figuring out which transceiver is "the
    // real one" up front, fix up every audio transceiver on the
    // connection: make sure each one is sendrecv, and if it's missing our
    // mic as its sender, attach it.
    const isAudioTransceiver = (t) => {
        const senderKind = t.sender && t.sender.track && t.sender.track.kind;
        const receiverKind = t.receiver && t.receiver.track && t.receiver.track.kind;
        return senderKind === "audio" || receiverKind === "audio";
    };

    for (const t of peer.getTransceivers().filter(isAudioTransceiver)) {
        if (t.direction !== "sendrecv") {
            t.direction = "sendrecv";
        }

        if (microphoneTrack && (!t.sender || !t.sender.track)) {
            try {
                await t.sender.replaceTrack(microphoneTrack);
            } catch (error) {
                console.error("Failed to attach microphone to transceiver:", error);
            }
        }
    }

    const answer = await peer.createAnswer();
    await peer.setLocalDescription(answer);
    await sendAnswer(answer);
}

async function sendAnswer(answer) {
    const response = await fetch(`${API}/webrtc/answer`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            ...getAuthHeaders()
        },
        body: JSON.stringify({
            session: sessionId,
            type: answer.type,
            sdp: answer.sdp
        })
    });

    if (!response.ok) {
        throw new Error(`Answer request failed: ${response.status}`);
    }

    console.log("Answer sent");
}

async function startListening() {
    if (peer) {
        console.log("Already listening");
        return;
    }

    try {
        updateBadge("Connecting...");
        refreshUI();

        await createPeer();
        await createMicrophone();
        await requestOffer();

        refreshUI();
    } catch (error) {
        console.error("Start listening error:", error);
        showError("Audio", error.message || "Unable to start live audio");
        await cleanupConnection();
        updateAudioStatus(false);
        refreshUI();
    }
}

function closeServerSessionBeacon(sessionToClose) {
    // Issue 4 fix: browsers frequently kill in-flight async work (including
    // fetch) once beforeunload/unload finishes, so the "session closed"
    // notification can silently never reach the server. sendBeacon is
    // designed specifically to survive page teardown.
    if (!sessionToClose) {
        return false;
    }

    if (!navigator.sendBeacon) {
        return false;
    }

    try {
        const payload = JSON.stringify({ session: sessionToClose });
        const blob = new Blob([payload], { type: "application/json" });
        return navigator.sendBeacon(`${API}/webrtc/close`, blob);
    } catch (error) {
        console.error("sendBeacon close error:", error);
        return false;
    }
}

async function closeServerSession(sessionToClose) {
    if (!sessionToClose) {
        return;
    }

    try {
        await fetch(`${API}/webrtc/close`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                ...getAuthHeaders()
            },
            body: JSON.stringify({
                session: sessionToClose
            })
        });
    } catch (error) {
        console.error("Close session error:", error);
    }
}

async function stopListening() {
    const sessionToClose = sessionId;

    connected = false;
    reconnecting = false;
    clearReconnectTimer();

    await cleanupConnection();
    await closeServerSession(sessionToClose);

    updateAudioStatus(false);
    updateTalkButton(false);
    refreshUI();
}

// ==========================================
// Reconnect Manager
// ==========================================

function clearReconnectTimer() {
    if (!webrtcreconnectTimer) {
        return;
    }

    clearTimeout(webrtcreconnectTimer);
    webrtcreconnectTimer = null;
}

function reconnect() {
    if (reconnecting || webrtcreconnectTimer) {
        return;
    }

    reconnecting = true;

    webrtcreconnectTimer = setTimeout(async () => {
        webrtcreconnectTimer = null;

        console.log("Reconnecting...");

        try {
            await stopListening();
            await startListening();
        } catch (error) {
            console.error("Reconnect error:", error);
            reconnecting = false;
            updateAudioStatus(false);
            refreshUI();
        }
    }, 3000);
}

// ==========================================
// Cleanup Manager
// ==========================================

async function cleanupConnection() {
    connected = false;

    // Issue 2 fix: close the peer connection first. Disabling the track
    // beforehand doesn't do anything useful once we're tearing everything
    // down anyway, and closing the peer first makes the intent of this
    // function ("shut the connection down") clearer to read top-to-bottom.
    if (peer) {
        try {
            peer.ontrack = null;
            peer.onicecandidate = null;
            peer.onconnectionstatechange = null;
            peer.oniceconnectionstatechange = null;
            peer.close();
        } catch (error) {
            console.error("Peer cleanup error:", error);
        }

        peer = null;
    }

    if (localStream) {
        localStream.getTracks().forEach((track) => {
            track.stop();
        });

        localStream = null;
    }

    if (remoteAudio) {
        remoteAudio.srcObject = null;
    }

    microphoneTrack = null;
    audioSender = null;
    sessionId = null;
}

// ==========================================
// Recording / Volume / Mute
// ==========================================

function startAudioRecording() {
    if (!remoteAudio || !remoteAudio.srcObject) {
        showError("Recording", "No live audio to record yet");
        return;
    }

    if (audioRecording) {
        return;
    }

    audioRecordedChunks = [];

    try {
        audioRecorder = new MediaRecorder(remoteAudio.srcObject);
    } catch (error) {
        console.error("MediaRecorder error:", error);
        showError("Recording", "Recording isn't supported in this browser");
        return;
    }

    audioRecorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
            audioRecordedChunks.push(event.data);
        }
    };

    audioRecorder.onstop = () => {
        if (audioRecordedChunks.length === 0) {
            return;
        }

        const blob = new Blob(audioRecordedChunks, { type: "audio/webm" });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        const stamp = new Date().toISOString().replace(/[:.]/g, "-");

        link.href = url;
        link.download = `securewatch-audio-${stamp}.webm`;
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);

        audioRecordedChunks = [];
    };

    audioRecorder.start();
    audioRecording = true;

    const button = document.getElementById("recordAudioBtn");
    if (button) {
        button.textContent = "⏺ Stop & Save";
        button.classList.add("active");
    }

    showSuccess("Recording", "Recording live audio");
}

function stopAudioRecording() {
    if (!audioRecording || !audioRecorder) {
        return;
    }

    if (audioRecorder.state !== "inactive") {
        audioRecorder.stop();
    }

    audioRecording = false;

    const button = document.getElementById("recordAudioBtn");
    if (button) {
        button.textContent = "⏺ Record";
        button.classList.remove("active");
    }
}

function toggleAudioRecording() {
    if (audioRecording) {
        stopAudioRecording();
        return;
    }

    startAudioRecording();
}

function setAudioVolume(value) {
    if (!remoteAudio) {
        return;
    }

    const volume = Math.min(100, Math.max(0, Number(value)));

    remoteAudio.volume = volume / 100;
    remoteAudio.muted = volume === 0;

    const label = document.getElementById("audioVolumeLabel");
    if (label) {
        label.textContent = `${volume}%`;
    }

    const muteButton = document.getElementById("muteAudioBtn");
    if (muteButton) {
        muteButton.innerHTML = volume === 0
            ? '<i class="fa-solid fa-volume-xmark"></i>'
            : '<i class="fa-solid fa-volume-high"></i>';
    }
}

function toggleAudioMute() {
    if (!remoteAudio) {
        return;
    }

    const slider = document.getElementById("audioVolumeSlider");

    if (!remoteAudio.muted) {
        // Remember the current level so unmuting restores it instead of
        // snapping back to 100%.
        audioMutedBeforeMute = remoteAudio.volume || 1;
        remoteAudio.muted = true;

        if (slider) {
            slider.value = 0;
        }

        const label = document.getElementById("audioVolumeLabel");
        if (label) {
            label.textContent = "0%";
        }

        const muteButton = document.getElementById("muteAudioBtn");
        if (muteButton) {
            muteButton.innerHTML = '<i class="fa-solid fa-volume-xmark"></i>';
        }

        return;
    }

    remoteAudio.muted = false;
    const restored = Math.round((audioMutedBeforeMute || 1) * 100);

    if (slider) {
        slider.value = restored;
    }

    setAudioVolume(restored);
}

// ==========================================
// Initialize
// ==========================================

function initializeWebRTC() {
    createRemoteAudio();
    updateAudioStatus(false);
    updateTalkButton(false);
    refreshUI();
}

window.addEventListener("DOMContentLoaded", initializeWebRTC);

window.addEventListener("beforeunload", () => {
    // Issue 4 fix: try sendBeacon first since it's reliable during
    // teardown; fall back to the best-effort fetch-based path only if
    // sendBeacon isn't available or fails to queue.
    const sessionToClose = sessionId;
    const beaconSent = closeServerSessionBeacon(sessionToClose);

    if (!beaconSent) {
        stopListening().catch((error) => {
            console.error("Before unload cleanup error:", error);
        });
    }
});

// ==========================================
// Export Functions
// ==========================================

window.startListening = startListening;
window.stopListening = stopListening;
window.toggleTalk = toggleTalk;
window.startTalking = startTalking;
window.stopTalking = stopTalking;
window.cleanupConnection = cleanupConnection;
window.toggleAudioRecording = toggleAudioRecording;
window.setAudioVolume = setAudioVolume;
window.toggleAudioMute = toggleAudioMute;

console.log(
    "%cSecureWatch WebRTC Ready",
    "color:#00E676;font-size:15px;font-weight:bold"
);