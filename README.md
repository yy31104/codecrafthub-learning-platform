# CodeCraftHub Learning Management Platform

CodeCraftHub is a beginner-friendly learning management platform built with Python Flask and a plain HTML/CSS/JavaScript dashboard. It stores course records in a local `courses.json` file and does not use a database.

## Features

- Create, view, update, and delete courses through REST API endpoints.
- Single-file responsive dashboard for local browser use.
- JSON file storage using `courses.json`.
- Server-generated course IDs and UTC creation timestamps.
- Backend validation for required fields, empty strings, date format, and status values.
- Clear JSON success and error responses.
- CORS enabled for local frontend access.

## Project Structure

```text
codecrafthub-learning-platform/
|-- app.py
|-- dashboard.html
|-- requirements.txt
|-- README.md
|-- curl_test_commands.md
|-- .gitignore
`-- courses.json             # generated at runtime and ignored by git
```

## Prerequisites

- Python 3.10 or newer
- Windows PowerShell, Command Prompt, or another terminal
- A modern web browser

## Setup Instructions

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this command for the current session and try again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run the Flask Backend

Start the API server:

```powershell
python app.py
```

The backend runs at:

```text
http://localhost:5000
```

`courses.json` is generated automatically when the app starts or when the API first reads course data. This file is runtime data and is ignored by git.

## Open the Dashboard

With the Flask backend running, open `dashboard.html` directly in your browser. You can double-click the file or open it from the browser's file menu.

The dashboard calls this API base URL:

```text
http://localhost:5000/api/courses
```

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/courses` | Create a course |
| GET | `/api/courses` | Get all courses |
| GET | `/api/courses/<id>` | Get one course by ID |
| PUT | `/api/courses/<id>` | Update one course by ID using a full course payload |
| DELETE | `/api/courses/<id>` | Delete one course by ID |

For `PUT`, this implementation expects a full update payload. Send `name`, `description`, `target_date`, and `status` together. Partial updates are not used in this project.

## Course Schema

```json
{
  "id": 1,
  "name": "Python Basics",
  "description": "Learn Python fundamentals.",
  "target_date": "2026-08-15",
  "status": "Not Started",
  "created_at": "2026-05-31T12:00:00.000000+00:00"
}
```

Valid status values are `Not Started`, `In Progress`, and `Completed`.

## PowerShell API Examples

On Windows, `Invoke-RestMethod` is recommended because it works naturally with PowerShell objects and JSON.

PowerShell also has a `curl` alias, and `curl.exe` JSON bodies can be difficult to quote correctly. If you use `curl.exe`, be careful with escaping. The examples below use `Invoke-RestMethod`.

Create a course:

```powershell
$course = @{
  name = 'Python Basics'
  description = 'Learn Python fundamentals'
  target_date = '2026-08-15'
  status = 'Not Started'
}

Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/courses' -ContentType 'application/json' -Body ($course | ConvertTo-Json)
```

Get all courses:

```powershell
Invoke-RestMethod -Method Get -Uri 'http://localhost:5000/api/courses'
```

Get one course:

```powershell
Invoke-RestMethod -Method Get -Uri 'http://localhost:5000/api/courses/1'
```

Update a course with a full PUT payload:

```powershell
$updatedCourse = @{
  name = 'Python Basics Updated'
  description = 'Practice Python with projects'
  target_date = '2026-09-01'
  status = 'In Progress'
}

Invoke-RestMethod -Method Put -Uri 'http://localhost:5000/api/courses/1' -ContentType 'application/json' -Body ($updatedCourse | ConvertTo-Json)
```

Delete a course:

```powershell
Invoke-RestMethod -Method Delete -Uri 'http://localhost:5000/api/courses/1'
```

Missing required fields:

```powershell
try {
  $badCourse = @{
    name = ''
    target_date = '2026-08-15'
  }

  Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/courses' -ContentType 'application/json' -Body ($badCourse | ConvertTo-Json) -ErrorAction Stop
} catch {
  $_.ErrorDetails.Message
}
```

Invalid date:

```powershell
try {
  $badCourse = @{
    name = 'Bad Date'
    description = 'Test invalid date'
    target_date = '08-15-2026'
    status = 'Not Started'
  }

  Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/courses' -ContentType 'application/json' -Body ($badCourse | ConvertTo-Json) -ErrorAction Stop
} catch {
  $_.ErrorDetails.Message
}
```

Invalid status:

```powershell
try {
  $badCourse = @{
    name = 'Bad Status'
    description = 'Test invalid status'
    target_date = '2026-08-15'
    status = 'Started'
  }

  Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/courses' -ContentType 'application/json' -Body ($badCourse | ConvertTo-Json) -ErrorAction Stop
} catch {
  $_.ErrorDetails.Message
}
```

Malformed JSON:

```powershell
try {
  Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/courses' -ContentType 'application/json' -Body '{"name":"Broken JSON"' -ErrorAction Stop
} catch {
  $_.ErrorDetails.Message
}
```

Missing ID:

```powershell
try {
  Invoke-RestMethod -Method Get -Uri 'http://localhost:5000/api/courses/9999' -ErrorAction Stop
} catch {
  $_.ErrorDetails.Message
}
```

More copy-pasteable PowerShell commands are available in `curl_test_commands.md`.

## Troubleshooting

### Port 5000 is already in use

Stop the other process using port 5000, then run:

```powershell
python app.py
```

On Windows, you can find the process with:

```powershell
netstat -ano | findstr :5000
```

### Backend is not running

If the dashboard shows a network error, start the Flask backend first:

```powershell
python app.py
```

### CORS issues

This project uses `flask-cors` to allow local browser access. Make sure dependencies were installed with:

```powershell
python -m pip install -r requirements.txt
```

### PowerShell API command usage

In PowerShell, `curl` may point to `Invoke-WebRequest`, and `curl.exe` JSON bodies can be tricky to quote correctly. Prefer `Invoke-RestMethod` for this project.
