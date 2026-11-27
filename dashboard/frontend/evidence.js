// ==========================================
// SecureWatch AI - Evidence Module
// ==========================================

const API = window.location.origin;
let rawEvidence = [];
let filteredEvidence = [];
let activeFilter = 'ALL';

// ==========================================
// Auth Header Helpers
// ==========================================

function getAuthHeaders() {
    const token = localStorage.getItem("securewatch_token");
    if (!token) return {};
    return { "Authorization": "Bearer " + token };
}

function handleAuthFailure(status) {
    if (status === 401) {
        localStorage.removeItem("securewatch_token");
        localStorage.removeItem("securewatch_user");
        window.location = "/login";
        return true;
    }
    return false;
}

function mediaUrl(path) {
    if (!path) return '';
    const token = localStorage.getItem("securewatch_token") || "";
    return `${path}${path.includes("?") ? "&" : "?"}token=${encodeURIComponent(token)}`;
}

// ==========================================
// Startup & Data Load
// ==========================================

window.onload = async () => {
    await loadEvidenceGallery();
};

async function loadEvidenceGallery() {
    try {
        const response = await fetch(`${API}/evidence/all`, {
            headers: getAuthHeaders()
        });

        if (handleAuthFailure(response.status)) return;

        rawEvidence = await response.json();
        filteredEvidence = [...rawEvidence].reverse();
        renderEvidence();
    } catch (e) {
        console.error("Error fetching evidence:", e);
    }
}

// ==========================================
// Render Function
// ==========================================

function renderEvidence() {
    const container = document.getElementById("eventContainer");
    container.innerHTML = "";

    if (!filteredEvidence || filteredEvidence.length === 0) {
        container.innerHTML = `
        <div class="empty">
            <i class="fa-solid fa-folder-open"></i>
            <h2>No Evidence Found</h2>
        </div>`;
        return;
    }

    filteredEvidence.forEach(event => {
        const riskClass = (event.risk_level || "LOW").toLowerCase();

        container.innerHTML += `
        <div class="event-card">
            <div class="event-header">
                <div>
                    <h2>${event.event_type || "Intrusion Event"}</h2>
                    <p>ID: ${event.event_id}</p>
                </div>
                <div class="risk-tag ${riskClass}">
                    ${event.risk_level || "LOW"}
                </div>
            </div>

            <div class="event-image" onclick="openImage('${mediaUrl(`${API}/image/${event.photo_path}`)}')">
                <img src="${mediaUrl(`${API}/image/${event.photo_path}`)}" loading="lazy" alt="Evidence Photo" />
            </div>

            <div class="event-info">
                <div class="event-info-box">
                    <span>Photo</span>
                    <strong title="${getFile(event.photo_path)}">${getFile(event.photo_path)}</strong>
                </div>
                <div class="event-info-box">
                    <span>Video</span>
                    <strong title="${getFile(event.video_path)}">${getFile(event.video_path)}</strong>
                </div>
                <div class="event-info-box">
                    <span>Audio</span>
                    <strong title="${getFile(event.audio_path)}">${getFile(event.audio_path)}</strong>
                </div>
            </div>

            <div class="event-buttons">
                ${event.video_path ? `<button class="btn-action" onclick="playVideo('${event.video_path}')"><i class="fa-solid fa-video"></i> Video</button>` : ""}
                ${event.audio_path ? `<button class="btn-action" onclick="playAudio('${event.audio_path}')"><i class="fa-solid fa-microphone"></i> Audio</button>` : ""}
                <button class="btn-action" onclick="viewMetadata('${event.event_id}')"><i class="fa-solid fa-circle-info"></i> Info</button>
                <button class="btn-action" onclick="downloadEvent('${event.event_id}')"><i class="fa-solid fa-download"></i></button>
                <button class="btn-action danger" onclick="deleteEvent('${event.event_id}')"><i class="fa-solid fa-trash"></i></button>
            </div>
        </div>`;
    });

    updateStats();
}

// ==========================================
// Summary Stats
// ==========================================

function updateStats() {
    const total = document.getElementById("statTotal");
    const high = document.getElementById("statHigh");
    const medium = document.getElementById("statMedium");
    const low = document.getElementById("statLow");

    if (!total) return;

    const counts = { HIGH: 0, MEDIUM: 0, LOW: 0 };

    rawEvidence.forEach(item => {
        const level = (item.risk_level || "LOW").toUpperCase();
        if (counts[level] !== undefined) counts[level]++;
    });

    total.textContent = rawEvidence.length;
    high.textContent = counts.HIGH;
    medium.textContent = counts.MEDIUM;
    low.textContent = counts.LOW;
}

// ==========================================
// Filtering & Search
// ==========================================

function filterByRisk(level) {
    activeFilter = level;

    document.querySelectorAll('.filter-btn').forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');

    applyFilters();
}

function filterEvidence() {
    applyFilters();
}

function applyFilters() {
    const query = document.getElementById('searchInput').value.toLowerCase();

    filteredEvidence = [...rawEvidence].reverse().filter(item => {
        const matchesRisk = activeFilter === 'ALL' || (item.risk_level && item.risk_level.toUpperCase() === activeFilter);
        const matchesSearch = item.event_id.toString().toLowerCase().includes(query) ||
            (item.event_type && item.event_type.toLowerCase().includes(query)) ||
            (item.risk_level && item.risk_level.toLowerCase().includes(query));

        return matchesRisk && matchesSearch;
    });

    renderEvidence();
}

// ==========================================
// Action Handlers
// ==========================================

function getFile(path) {
    if (!path) return "--";
    return path.split("/").pop();
}

function openImage(src) {
    const lightbox = document.getElementById("imageLightbox");
    const img = document.getElementById("lightboxImage");

    if (!lightbox || !img) {
        window.open(src, "_blank");
        return;
    }

    img.src = src;
    lightbox.style.display = "flex";
}

function closeLightbox() {
    const lightbox = document.getElementById("imageLightbox");
    if (lightbox) lightbox.style.display = "none";
}

function playVideo(path) {
    if (!path || path === "PROCESSING") {
        alert("Video is still processing.");
        return;
    }
    window.open(mediaUrl(`${API}/video/${path}`), "_blank");
}

function playAudio(path) {
    if (!path || path === "PROCESSING") {
        alert("Audio is still processing.");
        return;
    }
    window.open(mediaUrl(`${API}/audio/${path}`), "_blank");
}

async function viewMetadata(id) {
    try {
        const response = await fetch(`${API}/event/${id}`, {
            headers: getAuthHeaders()
        });

        if (handleAuthFailure(response.status)) return;

        const data = await response.json();

        const rows = document.getElementById("metadataRows");
        const modal = document.getElementById("metadataModal");

        if (!rows || !modal) {
            alert(
                `Event Metadata\n` +
                `-------------------\n` +
                `Event ID   : ${data.event_id}\n` +
                `Type       : ${data.event_type}\n` +
                `Risk Level : ${data.risk_level}\n` +
                `Risk Score : ${data.risk_score}%`
            );
            return;
        }

        rows.innerHTML = `
            <div class="metadata-row"><span>Event ID</span><strong>${data.event_id}</strong></div>
            <div class="metadata-row"><span>Type</span><strong>${data.event_type || "--"}</strong></div>
            <div class="metadata-row"><span>Risk Level</span><strong>${data.risk_level || "--"}</strong></div>
            <div class="metadata-row"><span>Risk Score</span><strong>${data.risk_score != null ? data.risk_score + "%" : "--"}</strong></div>
        `;

        modal.style.display = "flex";
    } catch (e) {
        console.error("Error retrieving metadata:", e);
    }
}

function closeMetadataModal() {
    const modal = document.getElementById("metadataModal");
    if (modal) modal.style.display = "none";
}

function downloadEvent(id) {
    window.location = mediaUrl(`${API}/evidence/download/${id}`);
}

async function deleteEvent(id) {
    if (!confirm("Are you sure you want to permanently delete this evidence package?")) return;

    try {
        const response = await fetch(`${API}/evidence/delete/${id}`, {
            method: "DELETE",
            headers: getAuthHeaders()
        });

        if (handleAuthFailure(response.status)) return;

        const data = await response.json();
        alert(data.message || "Event deleted successfully.");
        await loadEvidenceGallery();
    } catch (e) {
        console.error("Error deleting event:", e);
    }
}