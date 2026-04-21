# DevTrack Backend API

DevTrack is a minimal Django backend API for tracking engineering issues.  
It supports creating reporters, creating issues, and listing/filtering issue data stored in JSON files.

## How to run

1. Create and activate virtual environment:
   - PowerShell:
     - `python -m venv .venv`
     - `.\.venv\Scripts\Activate.ps1`
2. Install dependencies:
   - `pip install -r requirement.txt`
3. Run migrations (default Django setup):
   - `python manage.py migrate`
4. Start server:
   - `python manage.py runserver`

Base URL: `http://127.0.0.1:8000`

## API endpoints

### Reporter endpoints

- `POST /api/reporters/` - Create a reporter
- `GET /api/reporters/` - Get all reporters
- `GET /api/reporters/?id=1` - Get one reporter by ID

### Issue endpoints

- `POST /api/issues/` - Create an issue
- `GET /api/issues/` - Get all issues
- `GET /api/issues/?id=1` - Get one issue by ID
- `GET /api/issues/?status=open` - Filter issues by status

## OOP design

- `issues/models.py` contains:
  - `BaseEntity` abstract class with `validate()` and `to_dict()`
  - `Reporter` class with validation
  - `Issue` class with validation and `describe()`
  - `CriticalIssue` and `LowPriorityIssue` subclasses overriding `describe()`

## Data storage

This project stores records in:

- `reporters.json`
- `issues.json`

## Example requests

### Create reporter

`POST /api/reporters/`

```json
{
  "id": 1,
  "name": "Alex Kim",
  "email": "alex@example.com",
  "team": "backend"
}
```

### Create issue

`POST /api/issues/`

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

### Success response (201)

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1,
  "created_at": "2026-04-21 12:00:00.000000",
  "message": "[URGENT] Login button not working on mobile — needs immediate attention"
}
```

### Failure response (400)

```json
{
  "error": "Title cannot be empty"
}
```

### Not found response (404)

```json
{
  "error": "Issue not found"
}
```

## Design decision

I used plain JSON files instead of database models for issue/reporter storage because the assignment specifically focuses on OOP design and request handling flow. This keeps persistence simple and makes validation plus inheritance behavior easier to inspect in API responses.

## Postman evidence

Add screenshots in this section before submission:

- One success response screenshot (any endpoint)
- One failure response screenshot (any endpoint)
