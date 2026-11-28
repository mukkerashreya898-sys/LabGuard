const API_URL = "http://192.168.2.136:5000";

const admin =
JSON.parse(sessionStorage.getItem("admin") || "null");

if (!admin) {


window.location.href = "login.html";


}

async function loadDashboard() {


try {

    const response = await fetch(
        `${API_URL}/api/systems`
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.message);
    }

    renderDashboard(data.systems);

} catch (error) {

    console.error(error);

    document.getElementById("systems").innerHTML = `
        <div class="system-card locked">
            <h3>Unable to connect to backend</h3>
            <p>${error.message}</p>
            <p>
                Make sure Flask is running on port 5000.
            </p>
        </div>
    `;
}


}

function renderDashboard(systems) {


const container =
    document.getElementById("systems");

container.innerHTML = "";

let active = 0;
let free = 0;
let locked = 0;


systems.forEach(system => {

    if (system.status === "ACTIVE") active++;
    if (system.status === "FREE") free++;
    if (system.status === "LOCKED") locked++;


    const card =
        document.createElement("div");

    card.className =
        `system-card ${system.status.toLowerCase()}`;


    let studentHTML = `
        <p>
            <strong>Student:</strong>
            No student logged in
        </p>
    `;


    if (system.student) {

        studentHTML = `
            <p>
                <strong>Student:</strong>
                ${system.student.name}
            </p>

            <p>
                <strong>Username:</strong>
                ${system.student.username}
            </p>
        `;
    }


    let lockInfo = "";

    if (system.status === "LOCKED") {

        lockInfo = `
            <p>
                <strong>Reason:</strong>
                ${system.locked_reason || "Unknown"}
            </p>
        `;
    }


    let button = "";

    if (system.status === "LOCKED") {

        button = `
            <button
                class="action-btn unlock-btn"
                onclick="unlockSystem(${system.system_id})">
                🔓 Unlock System
            </button>
        `;

    } else {

        button = `
            <button
                class="action-btn lock-btn"
                onclick="lockSystem(${system.system_id})">
                🔒 Lock System
            </button>
        `;
    }


    card.innerHTML = `

        <div class="system-header">

            <h2>
                ${system.system_name}
            </h2>

            <span class="status ${system.status}">
                ${system.status}
            </span>

        </div>

        <div class="system-info">

            ${studentHTML}

            ${lockInfo}

            <p>
                <strong>System ID:</strong>
                ${system.system_id}
            </p>

        </div>

        ${button}

    `;

    container.appendChild(card);

});


document.getElementById("totalSystems")
    .textContent = systems.length;

document.getElementById("activeSystems")
    .textContent = active;

document.getElementById("freeSystems")
    .textContent = free;

document.getElementById("lockedSystems")
    .textContent = locked;


}

async function lockSystem(systemId) {


if (!confirm(
    "Are you sure you want to lock this system?"
)) {
    return;
}


try {

    const response = await fetch(
        `${API_URL}/api/systems/${systemId}/lock`,
        {
            method: "POST"
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.message);
    }

    alert("System locked successfully.");

    loadDashboard();

} catch (error) {

    alert(error.message);
}


}

async function unlockSystem(systemId) {


if (!confirm(
    "Unlock this system?"
)) {
    return;
}


try {

    const response = await fetch(
        `${API_URL}/api/systems/${systemId}/unlock`,
        {
            method: "POST"
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.message);
    }

    alert("System unlocked successfully.");

    loadDashboard();

} catch (error) {

    alert(error.message);
}


}

function logoutAdmin() {


sessionStorage.removeItem("admin");

window.location.href = "login.html";


}

loadDashboard();

// Refresh every 5 seconds.
setInterval(loadDashboard, 5000);
