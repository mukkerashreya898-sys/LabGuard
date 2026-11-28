# LabGuard

A small MCA minor project for monitoring four computer lab systems. It includes student/admin login, session tracking, system status, and admin lock/unlock. Flask and SQLite provide the backend; plain HTML, CSS, and JavaScript provide the frontend.

## Run on Windows

Install Python 3.10 or newer, then open Command Prompt in the LabGuard folder and run:

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Keep this terminal open and start the backend:

```bat
start_backend.bat
```

Open a second Command Prompt in the same folder and start the frontend. The frontend uses Python's built-in HTTP server and does not need the virtual environment activated:

```bat
start_frontend.bat
```

Open **http://127.0.0.1:5500/login.html** in a browser.

## Demo logins

- Admin: `admin / admin123`
- Students: `shreya`, `student2`, `student3`, or `student4`; password: `student123`

Use the admin dashboard to see system status and lock or unlock a system. The dashboard refreshes every five seconds. The database and sample accounts are created automatically when the backend starts.

To share the project, send the LabGuard folder without the local virtual environment or generated database. The project creates a fresh database automatically when the backend starts.
