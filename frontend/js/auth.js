/* ==========================
   LOGIN
========================== */

async function login() {

    const username =
        document.getElementById("email")
        .value.trim();

    const password =
        document.getElementById("password")
        .value;

    if (!username || !password) {

        showToast(
            "Please enter username and password",
            "error"
        );

        return;
    }

    try {

        const formData =
            new URLSearchParams();

        formData.append(
            "username",
            username
        );

        formData.append(
            "password",
            password
        );

        const response =
            await fetch(
                API + "/auth/login",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                        "application/x-www-form-urlencoded"
                    },

                    body: formData
                }
            );

        const data =
            await response.json();

        console.log(
            "LOGIN STATUS:",
            response.status
        );

        console.log(
            "LOGIN RESPONSE:",
            data
        );

        if (!response.ok) {

            showToast(
                data.detail ||
                data.message ||
                "Invalid credentials",
                "error"
            );

            return;
        }

        localStorage.setItem(
            "token",
            data.access_token
        );

        localStorage.setItem(
            "username",
            username
        );

        localStorage.setItem(
            "userEmail",
            username
        );

        showToast(
            "Login Successful",
            "success"
        );

        setTimeout(() => {

            window.location.href =
                "dashboard.html";

        }, 500);

    } catch (err) {

        console.error(err);

        showToast(
            "Server unavailable",
            "error"
        );
    }
}

/* ==========================
   SIGNUP
========================== */

async function signup() {

    const username =
        document.getElementById("email")
        .value.trim();

    const password =
        document.getElementById("password")
        .value;

    if (!username || !password) {

        showToast(
            "Please enter username and password",
            "error"
        );

        return;
    }

    if (password.length < 6) {

        showToast(
            "Password must be at least 6 characters",
            "error"
        );

        return;
    }

    try {

        const response =
            await fetch(
                API + "/auth/signup",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                        "application/json"
                    },

                    body: JSON.stringify({

                        username:
                            username,

                        password:
                            password
                    })
                }
            );

        const data =
            await response.json();

        console.log(
            "SIGNUP STATUS:",
            response.status
        );

        console.log(
            "SIGNUP RESPONSE:",
            data
        );

        if (!response.ok) {

            showToast(
                data.detail ||
                data.message ||
                "Signup failed",
                "error"
            );

            return;
        }

        showToast(
            "Account Created Successfully",
            "success"
        );

        setTimeout(() => {

            window.location.href =
                "login.html";

        }, 1000);

    } catch (err) {

        console.error(err);

        showToast(
            "Server unavailable",
            "error"
        );
    }
}