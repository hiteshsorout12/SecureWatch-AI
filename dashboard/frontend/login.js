// ==========================================
// SecureWatch AI
// login.js
// ==========================================

const API = window.location.origin;

// ==========================================
// Google Sign-In config
// ==========================================
//
// Fill this in with your OAuth client ID from
// https://console.cloud.google.com/apis/credentials (create an OAuth
// client ID, type "Web application", and add this server's URL under
// "Authorized JavaScript origins"). Leave blank to hide the Google
// button entirely - the rest of the login/signup page works fine
// without it.
const GOOGLE_CLIENT_ID = "";

// ==========================================
// Startup
// ==========================================

window.onload = () => {

    checkLogin();

    document
        .getElementById("loginForm")
        .addEventListener("submit", login);

    document
        .getElementById("signupForm")
        .addEventListener("submit", signup);

    initGoogleSignIn();

};

// ==========================================
// Auth mode toggle (login <-> signup)
// ==========================================

function toggleAuthMode() {

    const loginForm = document.getElementById("loginForm");
    const signupForm = document.getElementById("signupForm");
    const link = document.getElementById("authToggleLink");

    const showingSignup = signupForm.style.display !== "none";

    if (showingSignup) {

        signupForm.style.display = "none";
        loginForm.style.display = "";
        link.textContent = "New here? Create an account";

    } else {

        loginForm.style.display = "none";
        signupForm.style.display = "";
        link.textContent = "Already have an account? Log in";

    }

}

// ==========================================
// Login
// ==========================================

async function login(event) {

    event.preventDefault();

    const username = document
        .getElementById(
            "username"
        ).value.trim();

    const password = document
        .getElementById(
            "password"
        ).value;

    if (!username || !password) {

        setStatus(

            "Enter username and password",

            "red"

        );

        return;

    }

    try {

        const response = await fetch(

            `${API}/login`,

            {

                method: "POST",

                headers: {

                    "Content-Type":
                        "application/json"

                },

                body: JSON.stringify({

                    username,

                    password

                })

            }

        );

        const data = await response.json();

        if (data.success) {

            localStorage.setItem(

                "securewatch_token",

                data.token

            );

            localStorage.setItem(

                "securewatch_user",

                username

            );

            setStatus(

                "Login Successful",

                "#00c853"

            );

            setTimeout(() => {

                window.location = "/";

            }, 1000);

        }

        else {

            setStatus(

                data.message ||

                "Invalid Credentials",

                "#ef4444"

            );

        }

    }

    catch (e) {

        console.error(e);

        setStatus(

            "Server Error",

            "#ef4444"

        );

    }

}

// ==========================================
// Signup
// ==========================================

async function signup(event) {

    event.preventDefault();

    const name = document.getElementById("signupName").value.trim();
    const email = document.getElementById("signupEmail").value.trim();
    const username = document.getElementById("signupUsername").value.trim();
    const password = document.getElementById("signupPassword").value;

    if (!name || !email || !username || !password) {

        setSignupStatus("Fill in every field", "#ef4444");
        return;

    }

    if (password.length < 8) {

        setSignupStatus("Password must be at least 8 characters", "#ef4444");
        return;

    }

    try {

        const response = await fetch(`${API}/auth/signup`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                name,
                email,
                username,
                password
            })

        });

        const data = await response.json();

        if (data.success) {

            localStorage.setItem("securewatch_token", data.token);
            localStorage.setItem("securewatch_user", username);

            setSignupStatus("Account created", "#00c853");

            setTimeout(() => {
                window.location = "/";
            }, 800);

        } else {

            setSignupStatus(data.message || "Couldn't create account", "#ef4444");

        }

    } catch (e) {

        console.error(e);
        setSignupStatus("Server Error", "#ef4444");

    }

}

function setSignupStatus(message, color) {

    const status = document.getElementById("signupStatus");

    if (!status) {
        return;
    }

    status.innerHTML = message;
    status.style.color = color;

}

// ==========================================
// Sign in with Google
// ==========================================

function initGoogleSignIn() {

    const container = document.getElementById("googleSignInButton");
    const unavailable = document.getElementById("googleUnavailable");

    if (!GOOGLE_CLIENT_ID) {

        // Not configured - hide the button rather than show a broken one.
        if (container) container.style.display = "none";
        if (unavailable) unavailable.style.display = "none";
        return;

    }

    if (!window.google || !window.google.accounts) {

        // The GSI script hasn't loaded yet (slow network, or blocked) -
        // retry briefly instead of just failing silently.
        setTimeout(initGoogleSignIn, 300);
        return;

    }

    google.accounts.id.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: handleGoogleCredential
    });

    google.accounts.id.renderButton(container, {
        theme: "filled_black",
        size: "large",
        shape: "pill",
        width: 300
    });

}

async function handleGoogleCredential(response) {

    try {

        const result = await fetch(`${API}/auth/google`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                credential: response.credential
            })

        });

        const data = await result.json();

        if (data.success) {

            localStorage.setItem("securewatch_token", data.token);
            localStorage.setItem("securewatch_user", "");

            setStatus("Login Successful", "#00c853");

            setTimeout(() => {
                window.location = "/";
            }, 600);

        } else {

            const unavailable = document.getElementById("googleUnavailable");

            if (result.status === 501 && unavailable) {

                unavailable.style.display = "block";

            } else {

                setStatus(data.message || "Google sign-in failed", "#ef4444");

            }

        }

    } catch (e) {

        console.error(e);
        setStatus("Server Error", "#ef4444");

    }

}

// ==========================================
// Logout
// ==========================================

function logout() {

    localStorage.removeItem(

        "securewatch_token"

    );

    localStorage.removeItem(

        "securewatch_user"

    );

    window.location = "/login";

}

// ==========================================
// Check Login
// ==========================================

function checkLogin() {

    const token =

        localStorage.getItem(

            "securewatch_token"

        );

    if (

        token &&

        window.location.pathname ===

        "/login"

    ) {

        window.location = "/";

    }

}

// ==========================================
// Authentication Header
// ==========================================

function authHeaders() {

    return {

        "Authorization":

            "Bearer " +

            localStorage.getItem(

                "securewatch_token"

            )

    };

}

// ==========================================
// Session Expiry
// ==========================================

function sessionExpired() {

    alert(

        "Session Expired"

    );

    logout();

}

// ==========================================
// Status
// ==========================================

function setStatus(

    message,

    color

) {

    const status =

        document.getElementById(

            "loginStatus"

        );

    status.innerHTML = message;

    status.style.color = color;

}

// ==========================================
// Enter Key
// ==========================================

document.addEventListener(

    "keypress",

    function (e) {

        if (

            e.key === "Enter"

        ) {

            const signupForm = document.getElementById("signupForm");
            const visibleForm = signupForm && signupForm.style.display !== "none"
                ? signupForm
                : document.getElementById("loginForm");

            const button = visibleForm && visibleForm.querySelector("button[type=submit]");

            if (button) {
                button.click();
            }

        }

    }

);

// ==========================================
// Console
// ==========================================

console.log(

    "%c🔐 Login Module Loaded",

    "color:#4CAF50;font-size:14px;font-weight:bold"

);