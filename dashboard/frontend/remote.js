// ==========================================
// SecureWatch AI
// remote.js
// ==========================================

// ------------------------------------------
// Panic Mode
// ------------------------------------------

async function panicMode() {

    const ok = confirm(

        `🚨 PANIC MODE

This will immediately:

• 📸 Capture Evidence
• 🔊 Trigger Alarm
• 🔒 Lock Laptop
• 🚨 Activate Emergency

Continue?`

    );

    if (!ok)
        return;

    try {

        notifyWarning(

            "Panic Mode",

            "Executing emergency actions..."

        );

        const data = await postJSON(

            `${API}/remote/panic`

        );

        notifySuccess(

            "Emergency Activated",

            data.message

        );
        if (typeof loadLatestEvidence === "function") {
            await loadLatestEvidence();
        }

        await loadTimeline();

        await loadAnalytics();

        refreshDashboard();

    }

    catch (e) {

        console.error(e);

        notifyError(

            "Panic Failed",

            "Unable to activate panic mode."

        );

    }

}

// ------------------------------------------
// Remote Capture
// ------------------------------------------

async function remoteCapture() {

    try {

        const data = await postJSON(

            `${API}/remote/capture`

        );

        notifySuccess(

            "Capture Started",

            data.message

        );

    }

    catch (e) {

        console.error(e);

        notifyError(

            "Capture Failed",

            "Unable to capture image."

        );

    }

}

// ------------------------------------------
// Trigger Alarm
// ------------------------------------------

async function triggerAlarm() {

    try {

        const data = await postJSON(

            `${API}/remote/alarm`

        );

        notifyWarning(

            "Alarm Activated",

            data.message

        );
        await refreshDashboard();

    }

    catch (e) {

        console.error(e);

        notifyError(

            "Alarm Failed",

            "Unable to trigger alarm."

        );

    }

}// ------------------------------------------
// Toggle Alarm
// ------------------------------------------

async function toggleAlarm() {

    const btn = document.getElementById(
        "alarmBtn"
    );

    if (!btn)
        return;

    try {

        let url = "";

        if (
            btn.dataset.mode === "start"
        ) {

            url = `${API}/remote/alarm`;

        }

        else {

            url = `${API}/remote/alarm/stop`;

        }

        const data = await postJSON(
            url
        );

        if (
            btn.dataset.mode === "start"
        ) {

            btn.dataset.mode = "stop";

            btn.innerHTML = `
                <i class="fa-solid fa-stop"></i>
                Stop Alarm
            `;

            notifyWarning(
                "Alarm Activated",
                data.message
            );

        }

        else {

            btn.dataset.mode = "start";

            btn.innerHTML = `
                <i class="fa-solid fa-volume-high"></i>
                Start Alarm
            `;

            notifySuccess(
                "Alarm Stopped",
                data.message
            );

        }

        await refreshDashboard();

    }

    catch (e) {

        console.error(e);

        notifyError(
            "Alarm Failed",
            "Unable to control alarm."
        );

    }

}

// ------------------------------------------
// Lock Laptop
// ------------------------------------------

async function lockDevice() {

    if (

        !confirm(

            "Lock the protected laptop?"

        )

    ) {

        return;

    }

    try {

        const data = await postJSON(

            `${API}/remote/lock`

        );

        notifySuccess(

            "Laptop Locked",

            data.message

        );
        await refreshDashboard();

    }

    catch (e) {

        console.error(e);

        notifyError(

            "Lock Failed",

            "Unable to lock laptop."

        );

    }

}

async function sleepDevice() {

    if (

        !confirm(

            "Put the protected laptop to sleep?"

        )

    ) {

        return;

    }

    try {

        const data = await postJSON(

            `${API}/remote/sleep`

        );

        notifySuccess(

            "Laptop Sleeping",

            data.message

        );
        await refreshDashboard();

    }

    catch (e) {

        console.error(e);

        notifyError(

            "Sleep Failed",

            "Unable to put laptop to sleep."

        );

    }

}

async function restartDevice() {

    if (

        !confirm(

            "Restart the protected laptop now? Any unsaved work will be lost."

        )

    ) {

        return;

    }

    try {

        const data = await postJSON(

            `${API}/remote/restart`

        );

        notifySuccess(

            "Restart Sent",

            data.message

        );
        await refreshDashboard();

    }

    catch (e) {

        console.error(e);

        if (e.message && e.message.includes("403")) {

            notifyError(

                "Restart Failed",

                "Only the owner account can restart the laptop."

            );

        } else {

            notifyError(

                "Restart Failed",

                "Unable to restart laptop."

            );

        }

    }

}

async function shutdownDevice() {

    if (

        !confirm(

            "Shut down the protected laptop now? Any unsaved work will be lost."

        )

    ) {

        return;

    }

    try {

        const data = await postJSON(

            `${API}/remote/shutdown`

        );

        notifySuccess(

            "Shutdown Sent",

            data.message

        );
        await refreshDashboard();

    }

    catch (e) {

        console.error(e);

        if (e.message && e.message.includes("403")) {

            notifyError(

                "Shutdown Failed",

                "Only the owner account can shut down the laptop."

            );

        } else {

            notifyError(

                "Shutdown Failed",

                "Unable to shut down laptop."

            );

        }

    }

}

// ------------------------------------------
// Start Emergency
// ------------------------------------------

async function startEmergency() {

    try {

        await postJSON(

            `${API}/emergency/start`

        );

        notifyWarning(

            "Emergency Mode",

            "Emergency mode activated."

        );

        checkEmergency();

    }

    catch (e) {

        console.error(e);

        notifyError(

            "Emergency Failed",

            "Unable to start emergency."

        );

    }

}

// ------------------------------------------
// End Emergency
// ------------------------------------------

async function endEmergency() {

    try {

        const data = await postJSON(

            `${API}/emergency/end`

        );

        if (data.success) {

            notifySuccess(

                "Emergency Ended",

                "Monitoring resumed."

            );

            checkEmergency();

        }

    }

    catch (e) {

        console.error(e);

        notifyError(

            "Emergency Error",

            "Unable to stop emergency."

        );

    }

}

// ------------------------------------------
// Toggle Emergency
// ------------------------------------------

function toggleEmergency() {

    const button =

        $("emergencyBtn");

    if (!button)
        return;

    if (

        button.dataset.mode === "end"

    ) {

        endEmergency();

    }

    else {

        startEmergency();

    }

}

// ------------------------------------------
// Emergency Status
// ------------------------------------------

async function checkEmergency() {

    try {

        const data = await getJSON(

            `${API}/emergency/status`

        );

        const button =

            $("emergencyBtn");

        const badge =

            $("emergencyBadge");

        const status =

            $("securityStatus");

        if (!button)
            return;

        if (data.active) {

            button.dataset.mode = "end";

            button.classList.remove(

                "success-btn"

            );

            button.classList.add(

                "danger-btn"

            );

            button.innerHTML =

                "🛑 End Emergency";

            if (status)

                status.innerHTML =

                    "<span class='danger'>🔴 Emergency Active</span>";

            if (badge) {

                badge.style.display =

                    "flex";

                badge.innerHTML =

                    "🚨 ACTIVE";

            }

        }

        else {

            button.dataset.mode =

                "start";

            button.classList.remove(

                "danger-btn"

            );

            button.classList.add(

                "success-btn"

            );

            button.innerHTML =

                "🚨 Start Emergency";

            if (status)

                status.innerHTML =

                    "<span class='success'>🟢 Monitoring</span>";

            if (badge)

                badge.style.display =

                    "none";

        }

    }

    catch (e) {

        console.error(

            "Emergency Status Error:",

            e

        );

    }

}

// ------------------------------------------
// Refresh Dashboard
// ------------------------------------------

async function refreshDashboard() {

    try {

        await Promise.all([

            loadStatus(),

            typeof loadLatestEvidence === "function"
                ? loadLatestEvidence()
                : Promise.resolve(),

            loadAnalytics(),

            loadRiskAnalytics(),

            loadTimeline(),

            loadAlerts(),

            checkEmergency()

        ]);

        notifySuccess(

            "Dashboard",

            "Dashboard refreshed successfully."

        );

    }

    catch (e) {

        console.error(e);

    }

}

async function recordVideo() {

    const response = await fetch(

        `${API}/remote/record-video`,

        {
            method: "POST",
            headers: getAuthHeaders()
        }

    );

    const data = await response.json();

    alert(
        data.message
    );

}

// ------------------------------------------
// Console
// ------------------------------------------

console.log(

    "%c🎮 Remote Module Loaded",

    "color:#4CAF50;font-size:14px;font-weight:bold"

);