/* ==========================================
   API CONFIGURATION
========================================== */

const API = "http://127.0.0.1:8000";

/* ==========================================
   TOKEN HELPERS
========================================== */

function getToken() {

    return localStorage.getItem(
        "token"
    );
}

function getUsername() {

    return (
        localStorage.getItem(
            "username"
        ) ||

        localStorage.getItem(
            "userEmail"
        ) ||

        "Investor"
    );
}

/* ==========================================
   AUTH CHECK
========================================== */

function checkAuth() {

    const token =
        getToken();

    if (!token) {

        localStorage.clear();

        window.location.href =
            "login.html";

        return false;
    }

    return true;
}

/* ==========================================
   LOGOUT
========================================== */

function logout() {

    const confirmed =
        confirm(
            "Are you sure you want to logout?"
        );

    if (!confirmed)
        return;

    localStorage.removeItem(
        "token"
    );

    localStorage.removeItem(
        "username"
    );

    localStorage.removeItem(
        "userEmail"
    );

    showToast(
        "Logged out successfully",
        "success"
    );

    setTimeout(() => {

        window.location.href =
            "login.html";

    }, 500);
}

/* ==========================================
   API REQUEST WRAPPER
========================================== */

async function apiFetch(
    endpoint,
    options = {}
) {

    const headers = {

        ...(options.headers || {})
    };

    const token =
        getToken();

    if (token) {

        headers.Authorization =
            "Bearer " +
            token;
    }

    const response =
        await fetch(
            API + endpoint,
            {
                ...options,
                headers
            }
        );

    if (
        response.status === 401
    ) {

        localStorage.clear();

        window.location.href =
            "login.html";

        throw new Error(
            "Session expired"
        );
    }

    return response;
}