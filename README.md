# Full-Stack User CRUD Application

A beginner-friendly full-stack application for creating, viewing, editing, and
deleting users. The browser UI communicates with a FastAPI REST API, and MySQL
stores the records.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | HTML5, CSS3, JavaScript (Fetch API) |
| Backend | Python, FastAPI, Uvicorn |
| Database | MySQL |
| Validation | Pydantic |
| Password security | pwdlib with Argon2 |
| Environment settings | python-dotenv |
| Database driver | mysql-connector-python |

## Features

- Responsive single-page user form and table
- Create, read, update, and delete operations
- FastAPI request and response validation
- Unique email addresses
- Secure password hashing; plaintext passwords are never returned by the API
- Automatic `users` table creation
- Interactive API documentation through Swagger UI
- Clear validation and database error messages
- Support for API URLs with or without a trailing slash

## Project Structure

```text
.
|-- main.py               # FastAPI application, routes, models, and database logic
|-- requirements.txt      # Python dependencies
|-- .env                  # Local database credentials (not committed)
|-- .env.example          # Safe environment variable template
|-- static/
|   |-- index.html        # User management page
|   |-- app.js            # Fetch API requests and UI behavior
|   `-- styles.css        # Responsive page styling
|-- README.md             # Installation and implementation guide
`-- INTERVIEW_QA.md       # Project and Python full-stack interview guide
```

## Prerequisites

- Windows 10/11
- Python 3.10 or newer
- MySQL Server 8.0 or newer
- PowerShell
- A MySQL client such as MySQL Workbench or XAMPP

Check Python and pip:

```powershell
py --version
py -m pip --version
```

## Installation

### 1. Download or clone the project

```powershell
git clone <repository-url>
cd CRUD-tasks-using-HTML-JS-Python-MySQL-without-AI
```

If the project is already open in VS Code, open a terminal in the project
folder.

### 2. Create a virtual environment

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

The virtual environment can also be used without activation:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Installed dependencies include FastAPI, Uvicorn, MySQL Connector, python-dotenv,
Pydantic support, and the pwdlib Argon2 password-hashing package.

### 4. Create the MySQL database

Start MySQL, open MySQL Workbench or the MySQL terminal, and run:

```sql
CREATE DATABASE `crud python`;
```

The space in `crud python` requires backticks. The application creates the
`users` table when it receives its first database request.

```sql
CREATE TABLE IF NOT EXISTS users (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    firstname VARCHAR(100) NOT NULL,
    lastname VARCHAR(100) NOT NULL,
    emailId VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);
```

### 5. Configure environment variables

Copy the template:

```powershell
Copy-Item .env.example .env
```

Update `.env` with the local MySQL credentials:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=crud python
```

For a local XAMPP MySQL account that has no password:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DATABASE=crud python
```

Never commit `.env`. It is already excluded by `.gitignore`. Use a dedicated,
least-privilege MySQL account for deployed environments; do not use a
blank-password or root account.

## Running the Application

With the virtual environment active:

```powershell
python -m uvicorn main:app --reload
```

Open:

- Application: <http://127.0.0.1:8000/>
- Swagger UI: <http://127.0.0.1:8000/docs>
- Alternative documentation: <http://127.0.0.1:8000/redoc>

Stop the server with `Ctrl+C`.

To use another port:

```powershell
python -m uvicorn main:app --reload --port 8001
```

## How the Application Works

```text
Browser -> HTML/CSS/JavaScript -> Fetch API -> FastAPI route
        -> Pydantic validation -> MySQL Connector -> MySQL
        -> JSON response -> JavaScript rendering
```

### Frontend request flow

1. `index.html` loads the form and user table.
2. `app.js` calls `/api/users` when the page loads.
3. JavaScript sends JSON through `fetch()` for create and update operations.
4. The table is rerendered after create, update, delete, or refresh actions.
5. API errors are displayed in the status area.

### Backend request flow

1. `main.py` creates the FastAPI application.
2. Pydantic validates request bodies.
3. `get_connection()` opens MySQL and ensures the table exists.
4. Route functions execute parameterized SQL.
5. Pydantic serializes public `UserResponse` data.
6. Password hashes are never included in responses.

## REST API

All write endpoints use JSON.

| Method | URL | Success status | Purpose |
| --- | --- | --- | --- |
| `GET` | `/api/users` | `200` | List all users |
| `GET` | `/api/users/{id}` | `200` | Get one user |
| `POST` | `/api/users` | `201` | Create a user |
| `PUT` | `/api/users/{id}` | `200` | Update a user |
| `DELETE` | `/api/users/{id}` | `204` | Delete a user |

The leading route does not redirect to trailing-slash variants. Both forms are
accepted.

### Create user example

Request:

```http
POST /api/users
Content-Type: application/json
```

```json
{
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailId": "ada@example.com",
  "password": "strong-password"
}
```

PowerShell:

```powershell
$body = @{
    firstname = "Ada"
    lastname = "Lovelace"
    emailId = "ada@example.com"
    password = "strong-password"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/users" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

Response:

```json
{
  "id": 1,
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailId": "ada@example.com"
}
```

### List users example

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/users" -Method Get
```

### Get one user example

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/users/1" -Method Get
```

### Update user example

```powershell
$body = @{
    firstname = "Augusta Ada"
    lastname = "Lovelace"
    emailId = "ada@example.com"
    password = "new-strong-password"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/users/1" `
  -Method Put `
  -ContentType "application/json" `
  -Body $body
```

Editing always requires a new password in the current implementation.

### Delete user example

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/users/1" `
  -Method Delete
```

Successful deletion returns status `204 No Content` and no response body.

## Implementation Snippets

### FastAPI route

```python
@app.get("/api/users", response_model=list[UserResponse])
def list_users(connection=Depends(get_connection)):
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, firstname, lastname, emailId FROM users ORDER BY id"
    )
    users = cursor.fetchall()
    cursor.close()
    return users
```

### Pydantic validation

```python
class UserInput(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailId: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)
```

### Parameterized SQL

```python
cursor.execute(
    "SELECT id, firstname, lastname, emailId "
    "FROM users WHERE id = %s",
    (user_id,),
)
```

Parameterized queries pass values separately from SQL text, reducing SQL
injection risk. Never build SQL by concatenating user input.

### Password hashing

```python
password_hasher = PasswordHash.recommended()
hashed_password = password_hasher.hash(user.password)
```

### Frontend Fetch API

```javascript
async function request(url, options = {}) {
  const response = await fetch(url, options);
  const result = response.status === 204 ? null : await response.json();

  if (!response.ok) {
    throw new Error(result.detail || "The request could not be completed.");
  }

  return result;
}
```

## Database Inspection

List records without password values:

```sql
USE `crud python`;
SELECT id, firstname, lastname, emailId FROM users;
```

Inspect the table definition:

```sql
DESCRIBE users;
```

## Troubleshooting

| Problem | Solution |
| --- | --- |
| Cannot connect to MySQL | Start MySQL and verify host, port, username, password, and database name |
| Error 1045 | Credentials are rejected; verify MySQL login values in `.env` |
| Error 1049 | Create `crud python` or correct `MYSQL_DATABASE` |
| Access denied | Grant the application account table permissions |
| Port 8000 is busy | Run Uvicorn with `--port 8001` |
| Duplicate email | Use a different `emailId`; the table column is unique |
| Password rejected | Enter at least 8 characters |
| No users appear | Check MySQL, refresh the list, and inspect browser developer tools |
| `ModuleNotFoundError` | Activate `.venv` and run `pip install -r requirements.txt` |
| PowerShell activation blocked | Use the process-level execution policy command above |

## Security Notes

- Keep database credentials in `.env`.
- Do not log or return password hashes.
- Use HTTPS and authentication in production.
- Replace blank-password local credentials before deployment.
- Use the least-privilege database account needed by the application.
- Add rate limiting, CORS rules, security headers, and authorization as the
  project grows.

## Related Documentation

See [INTERVIEW_QA.md](./INTERVIEW_QA.md) for project-specific and commonly asked
Python full-stack interview questions and model answers.
