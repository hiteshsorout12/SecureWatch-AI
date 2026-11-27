// ==========================================
// SecureWatch AI
// Live Tracking Engine - Part 1
// ==========================================

let latitude = null;
let longitude = null;

let map = null;

let marker = null;

let accuracyCircle = null;

let routeLine = null;

let autoFollow = true;

let routePoints = [];

const DEFAULT_ZOOM = 19;

// ==========================================
// Initialize Leaflet Map
// ==========================================

function initializeMap() {

    if (typeof L === "undefined") {

        console.error("Leaflet library not loaded.");

        return;

    }

    if (map)
        return;

    map = L.map("map", {

        zoomControl: true,

        attributionControl: true

    });

    map.setView(

        [20.5937, 78.9629],

        5

    );

    L.tileLayer(

        "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",

        {

            maxZoom: 19,

            attribution:
                "&copy; OpenStreetMap contributors"

        }

    ).addTo(map);

    // User manually moved map
    map.on(

        "dragstart",

        () => {

            autoFollow = false;

        }

    );

    map.on(

        "zoomstart",

        () => {

            autoFollow = false;

        }

    );

}


// ==========================================
// Create Live Marker
// ==========================================

// ==========================================
// SecureWatch Marker
// ==========================================

function createMarker(lat, lng) {

    const icon = L.divIcon({

        className: "securewatch-marker",

        html: `

            <div class="pulse-ring"></div>

            <div class="marker-core">

                <i class="fa-solid fa-laptop"></i>

            </div>

        `,

        iconSize: [42, 42],

        iconAnchor: [21, 21]

    });

    marker = L.marker(

        [lat, lng],

        {

            icon: icon

        }

    ).addTo(map);

    marker.bindPopup(

        "<b>SecureWatch Laptop</b>"

    );

}


// ==========================================
// GPS Accuracy Circle
// ==========================================

function createAccuracyCircle(

    lat,

    lng,

    radius

) {

    accuracyCircle = L.circle(

        [lat, lng],

        {

            radius: radius || 15,

            color: "#1E88E5",

            fillColor: "#42A5F5",

            fillOpacity: 0.15,

            weight: 2

        }

    ).addTo(map);

}


// ==========================================
// Route Line
// ==========================================

function createRouteLine() {

    routeLine = L.polyline(

        [],

        {

            color: "#00E676",

            weight: 5,

            opacity: 0.9,

            lineJoin: "round",

            lineCap: "round"

        }

    ).addTo(map);

}

// ==========================================
// Update Live Location
// ==========================================

function updateLiveLocation(data) {

    latitude = Number(data.latitude);
    longitude = Number(data.longitude);

    setValue("latitude", latitude.toFixed(6));
    setValue("longitude", longitude.toFixed(6));

    setValue("cityCardFloating", data.city || "Unknown");
    setValue("cityCardGrid", data.city || "Unknown");

    setValue("country", data.country || "Unknown");
    setValue("countryCard", data.country || "Unknown");

    setValue("providerFloating", data.provider || "Unknown");
    setValue("providerCard", data.provider || "Unknown");

    setValue(
        "accuracy",
        data.accuracy
            ? `${Math.round(data.accuracy)} m`
            : "Unknown"
    );

    const updateTime =
        new Date(
            data.timestamp || Date.now()
        ).toLocaleTimeString();

    setValue("lastUpdate", updateTime);

    setValue(
        "deviceStatus",
        "ONLINE"
    );

    setValue(
        "trackingStatus",
        "🟢 LIVE"
    );

    moveMarker(
        latitude,
        longitude,
        data
    );

}

// ==========================================
// Move Marker
// ==========================================

function moveMarker(

    lat,

    lng,

    data

) {

    if (!map)
        return;

    // First Location

    if (!marker) {

        createMarker(

            lat,

            lng

        );

        createAccuracyCircle(

            lat,

            lng,

            data.accuracy || 20

        );

        map.flyTo(

            [lat, lng],

            DEFAULT_ZOOM

        );

    }

    else {

        marker.setLatLng(

            L.latLng(

                lat,

                lng

            )

        );

        accuracyCircle.setLatLng(

            [lat, lng]

        );

        accuracyCircle.setRadius(

            data.accuracy || 20

        );

    }

    updatePopup(data);

    updateRoute(

        lat,

        lng

    );

    if (

        autoFollow

    ) {

        map.panTo(

            [lat, lng],

            {

                animate: true,

                duration: 1

            }

        );

    }

}

function centerOnDevice() {

    if (

        !map ||

        !locationAvailable()

    )

        return;

    map.flyTo(

        [

            latitude,

            longitude

        ],

        DEFAULT_ZOOM,

        {

            animate: true

        }

    );

}

function clearRoute() {

    routePoints = [];

    if (routeLine)

        routeLine.setLatLngs([]);

}

function focusOnEmergency() {

    centerOnDevice();

    if (marker)

        marker.openPopup();

}

// ==========================================
// Update Marker Popup
// ==========================================

function updatePopup(data) {

    if (!marker)

        return;

    marker.setPopupContent(`

        <div style="min-width:220px">

            <h3>

                🛡 SecureWatch

            </h3>

            <hr>

            <b>📍 City</b>

            <br>

            ${data.city || "-"}

            <br><br>

            <b>🌎 Country</b>

            <br>

            ${data.country || "-"}

            <br><br>

            <b>🛰 Provider</b>

            <br>

            ${data.provider || "-"}

            <br><br>

            <b>🎯 Accuracy</b>

            <br>

            ${data.accuracy || "Unknown"} m

            <br><br>

            <b>Latitude</b>

            <br>

            ${latitude.toFixed(6)}

            <br>

            <b>Longitude</b>

            <br>

            ${longitude.toFixed(6)}

        </div>

    `);

}

// ==========================================
// Update Route
// ==========================================

function updateRoute(lat, lng) {

    if (routePoints.length > 0) {

        const last =
            routePoints[
            routePoints.length - 1
            ];

        if (

            last[0] === lat &&

            last[1] === lng

        ) {

            return;

        }

    }

    routePoints.push([lat, lng]);

    if (routePoints.length > 300) {

        routePoints.shift();

    }

    if (routeLine) {

        routeLine.setLatLngs(routePoints);

    }

}

// ==========================================
// Load Location
// ==========================================

async function loadLocation() {

    try {

        const response = await fetch(
            `${API}/api/location`,
            {
                headers: getAuthHeaders()
            }
        );

        const data = await response.json();

        if (

            !response.ok ||

            data.success === false

        ) {

            console.warn(

                "Location unavailable"

            );

            return;

        }

        updateLiveLocation(data);

    }

    catch (e) {

        console.error(

            "Location Error:",

            e

        );

    }

}

// ==========================================
// Manual Refresh
// ==========================================

async function refreshLocation() {

    const button = document.getElementById(

        "refreshLocationBtn"

    );

    if (button)

        button.disabled = true;

    await loadLocation();

    if (button)

        button.disabled = false;

    alert(

        "Location Updated"

    );

}

// ==========================================
// Open Navigation
// ==========================================

function navigateLocation() {

    if (!locationAvailable())

        return;

    window.open(

        `https://www.google.com/maps/dir/?api=1&destination=${latitude},${longitude}`,

        "_blank"

    );

}

// ==========================================
// Open Maps
// ==========================================

function openGoogleMaps() {

    if (!locationAvailable())

        return;

    window.open(

        `https://www.google.com/maps?q=${latitude},${longitude}`,

        "_blank"

    );

}

window.addEventListener(

    "DOMContentLoaded",

    () => {

        initializeMap();

        createRouteLine();

        loadLocation();

        if (typeof initializeSocket === "function") {

            initializeSocket();

        }

    }

);

// ==========================================
// Copy Coordinates
// ==========================================

async function copyCoordinates() {

    if (!locationAvailable())

        return;

    try {

        await navigator.clipboard.writeText(

            `${latitude}, ${longitude}`

        );

        alert(

            "Coordinates Copied"

        );

    }

    catch (e) {

        console.error(e);

    }

}

// ==========================================
// Helpers
// ==========================================

function locationAvailable() {

    return (

        latitude !== null &&

        longitude !== null

    );

}

function setValue(id, value) {

    const element = document.getElementById(id);

    if (!element)

        return;

    element.textContent = value;

}

function toggleAutoFollow() {

    autoFollow = !autoFollow;

    const status = document.getElementById(
        "trackingStatus"
    );

    if (status) {

        status.textContent = autoFollow
            ? "🛰 AUTO FOLLOW"
            : "📍 MANUAL";

    }

    console.log(
        "Auto Follow:",
        autoFollow
    );

}

// ==========================================
// Console
// ==========================================

console.log(

    "%c📍 Location Module Loaded",

    "color:#4CAF50;font-size:14px;font-weight:bold"

);