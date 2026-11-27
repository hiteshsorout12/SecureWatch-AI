// ==========================================
// SecureWatch AI
// utils.js
// ==========================================

const API = window.location.origin;

// ------------------------------------------
// Set Text Content
// ------------------------------------------

function setValue(id, value) {

    const element = document.getElementById(id);

    if (element) {

        element.textContent = value ?? "--";

    }

}

// ------------------------------------------
// Set HTML
// ------------------------------------------

function setHTML(id, value) {

    const element = document.getElementById(id);

    if (element) {

        element.innerHTML = value ?? "";

    }

}

// ------------------------------------------
// Create Info Row
// ------------------------------------------

function createRow(label, value) {

    return `

        <div class="info-row">

            <span class="label">

                ${label}

            </span>

            <span class="value">

                ${value ?? "--"}

            </span>

        </div>

    `;

}

// ------------------------------------------
// Auth Header
// ------------------------------------------

function getAuthHeaders() {

    const token = localStorage.getItem(
        "securewatch_token"
    );

    if (!token) {
        return {};
    }

    return {
        "Authorization": "Bearer " + token
    };
}

function handleAuthFailure(status) {

    if (status === 401) {

        localStorage.removeItem("securewatch_token");
        localStorage.removeItem("securewatch_user");

        if (window.location.pathname !== "/login") {
            window.location = "/login";
        }

        return true;
    }

    return false;
}

// ------------------------------------------
// Get JSON
// ------------------------------------------

async function getJSON(url) {

    const response = await fetch(url, {

        headers: getAuthHeaders()

    });

    if (handleAuthFailure(response.status)) {

        throw new Error("Authentication required");

    }

    if (!response.ok) {

        throw new Error(

            `HTTP ${response.status}`

        );

    }

    return await response.json();

}

// ------------------------------------------
// POST Request
// ------------------------------------------

async function postJSON(url, body = {}) {

    const response = await fetch(

        url,

        {

            method: "POST",

            headers: {

                "Content-Type": "application/json",

                ...getAuthHeaders()

            },

            body: JSON.stringify(body)

        }

    );

    if (handleAuthFailure(response.status)) {

        throw new Error("Authentication required");

    }

    if (!response.ok) {

        throw new Error(

            `HTTP ${response.status}`

        );

    }

    return await response.json();

}

// ------------------------------------------
// Format Date & Time
// ------------------------------------------

function formatDate(dateString) {

    if (!dateString) {

        return "--";

    }

    return new Date(

        dateString

    ).toLocaleString();

}

// ------------------------------------------
// Delay Helper
// ------------------------------------------

function sleep(ms) {

    return new Promise(

        resolve => setTimeout(

            resolve,

            ms

        )

    );

}

// ------------------------------------------
// Element Shortcut
// ------------------------------------------

function $(id) {

    return document.getElementById(id);

}

// ------------------------------------------
// Query Shortcut
// ------------------------------------------

function $$(selector) {

    return document.querySelectorAll(selector);

}

// ------------------------------------------
// Logout
// ------------------------------------------

function logout() {

    localStorage.removeItem("securewatch_token");
    localStorage.removeItem("securewatch_user");
    window.location = "/login";

}

// ------------------------------------------
// Console Banner
// ------------------------------------------

console.log(

    "%c🛡 SecureWatch AI Utils Loaded",

    "color:#4CAF50;font-size:15px;font-weight:bold;"

);