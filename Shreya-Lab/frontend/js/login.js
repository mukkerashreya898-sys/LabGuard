const API_URL = "http://192.168.2.136:5000";

let selectedRole = "student";

function selectRole(role) {


selectedRole = role;

document
    .getElementById("studentRole")
    .classList.toggle("active", role === "student");

document
    .getElementById("adminRole")
    .classList.toggle("active", role === "admin");


}

document
.getElementById("loginForm")
.addEventListener("submit", async function(event) {


    event.preventDefault();

    const username =
        document.getElementById("username").value.trim();

    const password =
        document.getElementById("password").value;

    const message =
        document.getElementById("message");

    message.className = "message";
    message.textContent = "Logging in...";

    const endpoint =
        selectedRole === "admin"
            ? "/api/auth/admin/login"
            : "/api/auth/student/login";

    try {
        const response = await fetch(
            API_URL + endpoint,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    username,
                    password
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.message || "Login failed"
            );
        }

        message.className = "message success";
        message.textContent = "Login successful.";

        if (selectedRole === "admin") {

            sessionStorage.setItem(
                "admin",
                JSON.stringify(data)
            );

            setTimeout(() => {
                window.location.href = "admin.html";
            }, 500);

        } else {

    if (data.requires_session_choice) {
        showSessionChoices(data);
    } else {
        sessionStorage.setItem(
            "student",
            JSON.stringify(data)
        );

        setTimeout(() => {
            showStudentSuccess(data);
        }, 500);
    }
}

    } catch (error) {

        message.className = "message error";
        message.textContent = error.message;
    }
});

async function chooseSession(action) {

    const studentData = JSON.parse(
        sessionStorage.getItem("student")
    );

    try {

        const response = await fetch(
            `${API_URL}/api/sessions/${studentData.session_id}/choice`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    action: action,
                    student_id: studentData.student.student_id
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message);
        }

        studentData.session_id = result.session_id;
        studentData.login_time = result.login_time;

        sessionStorage.setItem(
            "student",
            JSON.stringify(studentData)
        );

        showStudentSuccess(studentData);

    } catch (error) {

        alert(error.message);
    }
}

function showSessionChoices(data) {

    sessionStorage.setItem("student", JSON.stringify(data));

    document.querySelector(".login-card").innerHTML = `
        <div class="logo">🔄</div>

        <h1>Previous Session Found</h1>

        <p class="subtitle">
            Welcome, ${data.student.name}
        </p>

        <div class="demo-info">
            <p><strong>System:</strong> ${data.system.system_name}</p>
            <p><strong>Previous Session ID:</strong> ${data.session_id}</p>
        </div>

        <button class="login-btn"
            onclick="chooseSession('continue')">
            Continue Previous Work
        </button>

        <button class="login-btn"
            onclick="chooseSession('new')">
            Start New Session
        </button>
    `;
}

function showStudentSuccess(data) {


document.querySelector(".login-card").innerHTML = `
    <div class="logo">✅</div>

    <h1>Login Successful</h1>

    <p class="subtitle">
        Welcome, ${data.student.name}
    </p>

    <div class="demo-info">
        <p>
            <strong>System:</strong>
            ${data.system.system_name}
        </p>

        <p>
            <strong>Session ID:</strong>
            ${data.session_id}
        </p>

        <p>
            <strong>Login Time:</strong>
            ${new Date(data.login_time).toLocaleString()}
        </p>
    </div>

    <button
        class="login-btn"
        onclick="studentLogout(${data.session_id})">
        Logout
    </button>
`;


}

async function studentLogout(sessionId) {


try {

    const response = await fetch(
        `${API_URL}/api/sessions/${sessionId}/logout`,
        {
            method: "POST"
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.message);
    }

    alert("Logout successful.");

    sessionStorage.removeItem("student");

    window.location.reload();

} catch (error) {

    alert(error.message);
}


}
