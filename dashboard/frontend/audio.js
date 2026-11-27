// ==========================================
// SecureWatch AI
// audio.js
// ==========================================
let processor = null;

let source = null;

let listening = false;

let microphoneStream = null;

let talking = false;

let audioContext = null;





// -------------------------------------
// Start Listening
// -------------------------------------

async function startListening() {

    if (listening)
        return;

    try {

        const response = await fetch(
            `${API}/audio/start`,
            {
                method: "POST",
                headers: getAuthHeaders()
            }
        );

        const data = await response.json();

        if (!data.success) {

            alert(data.message);

            return;

        }

        listening = true;

        const status = document.getElementById("audioStatus");

        if (status) {

            status.innerHTML = "🟢 LIVE";

            status.classList.add("online");

        }

        document.getElementById("startListeningBtn").disabled = true;
        document.getElementById("stopListeningBtn").disabled = false;

        notifySuccess(
            "Audio",
            "Listening Started"
        );

        await startWebRTC();

    }

    catch (e) {

        console.error(e);

    }

}



// -------------------------------------
// Stop Listening
// -------------------------------------

async function stopListening() {

    if (!listening)
        return;

    try {

        await fetch(
            `${API}/audio/stop`,
            {
                method: "POST",
                headers: getAuthHeaders()
            }
        );

    }

    catch (e) {

        console.error(e);

    }

    listening = false;

    const status = document.getElementById("audioStatus");

    if (status) {

        status.innerHTML = "⚪ OFFLINE";

        status.classList.remove("online");

    }

    document.getElementById("startListeningBtn").disabled = false;
    document.getElementById("stopListeningBtn").disabled = true;

    await stopWebRTC();

}