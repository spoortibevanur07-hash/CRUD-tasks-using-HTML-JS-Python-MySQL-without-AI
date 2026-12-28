# User CRUD - FastAPI, MySQL, HTML, CSS, and JavaScript

A small, beginner-friendly REST API project with a single-page interface. You can
create, view, edit, and delete users without navigating away from the page.

## Features

- FastAPI serves the page and the `/api/users` REST endpoints.
- MySQL database: `crud python`; table: `users`.
- The table has an `id` primary key for selecting records, as well as the
  requested `firstname`, `lastname`, `emailId`, and `password` columns.
- Passwords are hashed before they are stored and are never included in API
  responses.
- The app creates the `users` table on the first database request. The
  single-page interface can still load while MySQL is stopped or unconfigured.
- Both slash and no-slash forms of the API URLs are supported without redirecting.

## Requirements

- Python 3.10 or newer
- MySQL Server 8.0 or newer

## 1. Create the MySQL database

Start MySQL and connect with a MySQL client, such as MySQL Workbench. Run:

```sql
CREATE DATABASE `crud python`;
```

The database name contains a space, so keep the backticks. On startup, the app
creates this table if it does not already exist:

```sql
CREATE TABLE users (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    firstname VARCHAR(100) NOT NULL,
    lastname VARCHAR(100) NOT NULL,
    emailId VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);
```

The additional `id` column is used by the API to identify a user when editing
or deleting it. Do not store plaintext passwords in this table.

## 2. Configure the project

Open PowerShell in the project directory. Create and activate a virtual
environment, then install the dependencies:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell prevents activation, either allow it for the current terminal
with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate
again, or run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set the connection values to match your
MySQL installation:

```powershell
Copy-Item .env.example .env
```

Edit `.env`:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=crud python
```

`MYSQL_DATABASE` must remain `crud python` unless you also create and configure
a database with a different name. Do not commit your `.env` file.

For a local XAMPP installation that still uses its default `root` account with
no password, set `MYSQL_USER=root` and leave the password value empty:

```dotenv
MYSQL_USER=root
MYSQL_PASSWORD=
```

This blank-password setting is for local development only. Do not use it for a
deployed application.

## 3. Run the app

From the project directory with the virtual environment active:

```powershell
python -m uvicorn main:app --reload
```

Open <http://127.0.0.1:8000/> in your browser. The single page contains the
user form and user list. The API documentation is available at
<http://127.0.0.1:8000/docs>.

To stop the server, press `Ctrl+C` in PowerShell.

## REST API

All endpoints use JSON. For example, a create request has this shape:

```json
{
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailId": "ada@example.com",
  "password": "choose-a-password"
}
```

| Method | URL | Purpose |
| --- | --- | --- |
| `GET` | `/api/users` | List users |
| `GET` | `/api/users/{id}` | Get one user |
| `POST` | `/api/users` | Create a user |
| `PUT` | `/api/users/{id}` | Replace a user's details |
| `DELETE` | `/api/users/{id}` | Delete a user |

Each endpoint also accepts a trailing slash. User responses contain `id`,
`firstname`, `lastname`, and `emailId`; they never contain the password or its
hash. Email addresses must be unique. Editing a user requires entering a new
password.

## Troubleshooting

- **Cannot connect to MySQL:** Make sure MySQL is running and that the host,
  port, username, and password in `.env` are correct.
- **`ERR_CONNECTION_REFUSED` at `127.0.0.1:8000`:** The FastAPI server is not
  running. In PowerShell, change to the project directory, activate `.venv`,
  then run `python -m uvicorn main:app --reload`. Keep that window open and
  wait for `Uvicorn running on http://127.0.0.1:8000` before opening the URL.
  If the server reports that port 8000 is in use, use the alternate-port
  command below and open its matching URL.
- **Unknown database:** Create the database using the SQL in step 1 and check
  that `MYSQL_DATABASE` matches exactly.
- **Access denied:** Grant the configured MySQL user permission to create and
  modify tables in `crud python`, or use a MySQL account that has those
  permissions.
- **MySQL error 1045:** MySQL rejected the username or password in `.env`.
  Verify that the same account can connect with MySQL Workbench or the MySQL
  command-line client, then restart Uvicorn after changing `.env`.
- **MySQL error 1049:** Create the `crud python` database and check that
  `MYSQL_DATABASE` in `.env` matches exactly.
- **Port 8000 is in use:** Start Uvicorn on another port, for example
  `python -m uvicorn main:app --reload --port 8001`, and open the matching URL.
- **A user cannot be saved:** Check the message shown on the page. Email
  addresses must be unique, and passwords must contain at least 8 characters.
