/* ==========================================
   AUTH CHECK
========================================== */

function checkAuth() {

    const token =
        localStorage.getItem(
            "token"
        );

    const isLoginPage =
        window.location.pathname
        .includes("login");

    if (
        !token &&
        !isLoginPage
    ) {

        showToast(
            "Session expired. Please login again.",
            "error"
        );

        setTimeout(() => {

            window.location.href =
                "login.html";

        }, 1000);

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

    const logoutBtn =
        document.querySelector(
            ".logout-item"
        );

    if (logoutBtn) {

        logoutBtn.innerHTML =
            "Signing Out...";

        logoutBtn.disabled =
            true;
    }

    localStorage.removeItem(
        "token"
    );

    localStorage.removeItem(
        "userEmail"
    );

    localStorage.removeItem(
        "username"
    );

    setTimeout(() => {

        window.location.href =
            "login.html";

    }, 500);
}

/* ==========================================
   FORMAT CURRENCY
========================================== */

function formatCurrency(value) {

    if (
        value === null ||
        value === undefined ||
        isNaN(value)
    ) {

        return "₹0";

    }

    return (
        "₹" +
        Number(value)
        .toLocaleString(
            "en-IN",
            {
                maximumFractionDigits: 2
            }
        )
    );
}

/* ==========================================
   FORMAT PNL
========================================== */

function formatPnL(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "₹0";

    }

    const num =
        Number(value);

    return (
        num > 0
            ? "+₹"
            : "₹"
    ) +
    num.toLocaleString(
        "en-IN"
    );
}

/* ==========================================
   FORMAT DATE
========================================== */

function formatDate(dateString) {

    if (!dateString)
        return "-";

    const date =
        new Date(
            dateString
        );

    return date.toLocaleString(
        "en-IN",
        {
            day: "2-digit",
            month: "short",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit"
        }
    );
}

/* ==========================================
   USER HELPERS
========================================== */

function getUsername() {

    return (

        localStorage.getItem(
            "username"
        )

        ||

        localStorage.getItem(
            "userEmail"
        )

        ||

        "Investor"

    );
}

function getToken() {

    return localStorage.getItem(
        "token"
    );
}

/* ==========================================
   TOAST NOTIFICATION
========================================== */

function showToast(
    message,
    type = "success"
) {

    const container =
        document.getElementById(
            "toastContainer"
        );

    if (!container) {

        console.log(
            type.toUpperCase() +
            ": " +
            message
        );

        return;
    }

    const toast =
        document.createElement(
            "div"
        );

    toast.className =
        `toast ${type}`;

    toast.innerText =
        message;

    container.appendChild(
        toast
    );

    setTimeout(() => {

        toast.classList.add(
            "show"
        );

    }, 50);

    setTimeout(() => {

        toast.classList.remove(
            "show"
        );

        setTimeout(() => {

            toast.remove();

        }, 300);

    }, 3000);
}

/* ==========================================
   SIDEBAR NAVIGATION
========================================== */

function setActiveNav(section) {

    document
        .querySelectorAll(
            ".nav-item"
        )
        .forEach(item => {

            item.classList.remove(
                "active"
            );

            if (
                item.dataset.section ===
                section
            ) {

                item.classList.add(
                    "active"
                );
            }
        });
}

/* ==========================================
   SIDEBAR TOGGLE
========================================== */

function toggleSidebar() {

    const sidebar =
        document.getElementById(
            "sidebar"
        );

    if (sidebar) {

        sidebar.classList.toggle(
            "collapsed"
        );
    }
}

/* ==========================================
   PAGE LOADER
========================================== */

function showLoader(
    elementId
) {

    const element =
        document.getElementById(
            elementId
        );

    if (!element)
        return;

    element.innerHTML = `
        <div class="skeleton"
             style="
             height:60px;
             border-radius:12px;">
        </div>
    `;
}

/* ==========================================
   ANIMATE KPI
========================================== */

function animateNumber(
    elementId,
    target
) {

    const element =
        document.getElementById(
            elementId
        );

    if (!element)
        return;

    let current = 0;

    const increment =
        target / 50;

    const timer =
        setInterval(() => {

            current += increment;

            if (
                current >= target
            ) {

                current = target;

                clearInterval(
                    timer
                );
            }

            element.innerText =
                formatCurrency(
                    Math.round(
                        current
                    )
                );

        }, 20);
}