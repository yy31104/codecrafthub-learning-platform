# CodeCraftHub PowerShell API Test Commands

Run these commands in Windows PowerShell after starting the Flask backend:

```powershell
python app.py
```

`Invoke-RestMethod` is recommended on Windows because it handles PowerShell objects and JSON cleanly. PowerShell `curl.exe` commands can work, but JSON quote escaping is easy to get wrong.

The examples below assume course ID `1`. If your POST response returns a different ID, use that ID in the GET, PUT, and DELETE commands.

## Helper for negative tests

Run this helper once if you want negative test commands to print the backend JSON error body clearly:

```powershell
function Show-ApiError {
  param($ErrorRecord)

  if ($ErrorRecord.ErrorDetails.Message) {
    $ErrorRecord.ErrorDetails.Message
    return
  }

  if ($ErrorRecord.Exception.Response) {
    $stream = $ErrorRecord.Exception.Response.GetResponseStream()
    if ($stream) {
      $reader = New-Object System.IO.StreamReader($stream)
      $reader.ReadToEnd()
      $reader.Dispose()
      return
    }
  }

  $ErrorRecord.Exception.Message
}
```

## POST create course

```powershell
$course = @{
  name = 'Python Basics'
  description = 'Learn Python fundamentals'
  target_date = '2026-08-15'
  status = 'Not Started'
}

Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/courses' -ContentType 'application/json' -Body ($course | ConvertTo-Json)
```

## GET all courses

```powershell
Invoke-RestMethod -Method Get -Uri 'http://localhost:5000/api/courses'
```

## GET course by id

```powershell
Invoke-RestMethod -Method Get -Uri 'http://localhost:5000/api/courses/1'
```

## PUT full course update

This implementation uses full update payloads. Include `name`, `description`, `target_date`, and `status` every time you update a course.

```powershell
$updatedCourse = @{
  name = 'Python Basics Updated'
  description = 'Practice Python with projects'
  target_date = '2026-09-01'
  status = 'In Progress'
}

Invoke-RestMethod -Method Put -Uri 'http://localhost:5000/api/courses/1' -ContentType 'application/json' -Body ($updatedCourse | ConvertTo-Json)
```

## DELETE course

```powershell
Invoke-RestMethod -Method Delete -Uri 'http://localhost:5000/api/courses/1'
```

## Negative validation example: missing required fields

```powershell
try {
  $badCourse = @{
    name = ''
    target_date = '2026-08-15'
  }

  Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/courses' -ContentType 'application/json' -Body ($badCourse | ConvertTo-Json) -ErrorAction Stop
} catch {
  Show-ApiError $_
}
```

## Negative validation example: invalid date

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
  Show-ApiError $_
}
```

## Negative validation example: invalid status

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
  Show-ApiError $_
}
```

## Negative validation example: malformed JSON

```powershell
try {
  Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/courses' -ContentType 'application/json' -Body '{"name":"Broken JSON"' -ErrorAction Stop
} catch {
  Show-ApiError $_
}
```

## Negative example: missing id

```powershell
try {
  Invoke-RestMethod -Method Get -Uri 'http://localhost:5000/api/courses/9999' -ErrorAction Stop
} catch {
  Show-ApiError $_
}
```
