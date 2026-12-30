# Interview Questions and Answers

This guide covers questions for the current FastAPI, MySQL, HTML, CSS, JavaScript
CRUD project and common Python full-stack interview topics.

## Project-Specific Questions

### 1. Explain this project in one minute.

**Answer:** This is a full-stack CRUD application. The frontend is built with
HTML, CSS, and JavaScript. It uses the Fetch API to call a FastAPI REST API.
The backend validates JSON with Pydantic, manages MySQL connections with
mysql-connector-python, and exposes create, read, update, and delete routes.
The `users` table stores user details and an Argon2 password hash. API responses
use `UserResponse`, so passwords are not returned.

### 2. What is CRUD?

**Answer:** CRUD means Create, Read, Update, and Delete. In this project,
`POST` creates a user, `GET` reads users, `PUT` updates a user, and `DELETE`
removes a user.

### 3. How do FastAPI routes work?

**Answer:** A decorator associates an HTTP method and path with a Python
function. For example, `@app.get("/api/users")` handles GET requests at that
URL. FastAPI passes validated path, query, or body values to the function.

### 4. How does the frontend communicate with the backend?

**Answer:** `static/app.js` uses `fetch()` to send HTTP requests to routes such
as `/api/users`. The backend returns JSON, and JavaScript renders the returned
data in the HTML table.

### 5. What does `Depends(get_connection)` do?

**Answer:** It tells FastAPI to run `get_connection()` when the route is called.
The dependency opens a MySQL connection, creates the table when necessary, yields
the connection to the route, and closes it after the request finishes.

### 6. How does Pydantic validate input?

**Answer:** `UserInput` defines data types and limits. Pydantic converts or
rejects values according to the model. Custom validators strip names and email
addresses and reject invalid email formats. FastAPI returns `422` when input
fails validation.

### 7. How are passwords protected?

**Answer:** The application uses `PasswordHash.recommended()` and stores the
result of `password_hasher.hash(password)` in MySQL. `UserResponse` does not
contain the password field, and the SQL SELECT statements for API responses
exclude it.

### 8. Why are SQL parameter placeholders used?

**Answer:** Placeholders keep SQL text separate from data values. MySQL receives
the values as parameters rather than executable SQL text. This is safer than
building SQL with string concatenation.

```python
cursor.execute(
    "SELECT * FROM users WHERE id = %s",
    (user_id,),
)
```

### 9. What HTTP status codes does this application use?

**Answer:** It uses `201` for creation, `200` for successful reads and updates,
`204` for successful deletion, `404` for missing users, `409` for duplicate
emails, `422` for invalid input, and `503` for database connection failures.

### 10. What happens if a duplicate email is submitted?

**Answer:** MySQL rejects it because `emailId` has a `UNIQUE` constraint.
The route catches `IntegrityError`, rolls back the transaction, and returns
`409 Conflict` with a readable message.

### 11. Why does updating a user require a password?

**Answer:** Because `update_user()` uses the same `UserInput` model as creation,
and that model requires a password. The current implementation replaces the old
password hash with a new hash whenever the user is updated.

### 12. How is an update different from a patch?

**Answer:** This route uses `PUT`, so it is designed to replace the complete
user input representation. The current request therefore includes all required
fields, including a password. `PATCH` would describe partial updates.

### 13. How is CORS relevant to this project?

**Answer:** CORS is not a concern for the current setup because the browser
frontend and API are served from the same origin. CORS would be required if a
separate frontend domain or port called this API directly.

### 14. What are the database credentials stored in `.env`?

**Answer:** Host, port, MySQL username, password, and database name are stored
there. `python-dotenv` loads them in `main.py`, and `.gitignore` excludes
`.env` from Git.

### 15. What is Swagger UI?

**Answer:** FastAPI generates interactive OpenAPI documentation at `/docs`.
It lets developers view routes, models, status codes, and test API requests
without a separate frontend.

### 16. How would you improve this project for production?

**Answer:** Add authentication and authorization, migrations, automated tests,
logging, pagination, CORS configuration, HTTPS, proper database pooling,
deployment configuration, and stronger secrets management. The password update
behavior could also be changed to require the existing password or permit
optional password updates.

## Python and FastAPI Interview Questions

### 17. What are list, tuple, set, and dictionary?

**Answer:** A list is mutable and ordered. A tuple is immutable and ordered.
A set is unordered and stores unique values. A dictionary stores key-value pairs
and is ordered in modern Python.

### 18. What is the difference between `*args` and `**kwargs`?

**Answer:** `*args` collects positional arguments into a tuple. `**kwargs`
collects keyword arguments into a dictionary.

```python
def example(*args, **kwargs):
    print(args)
    print(kwargs)

example(1, 2, name="Ada")
```

### 19. What is a generator?

**Answer:** A generator is an iterator that produces values lazily with
`yield`. `get_connection()` in this project is a generator-style dependency
because it yields a database connection and resumes afterward to close it.

### 20. What is the difference between deep and shallow copy?

**Answer:** A shallow copy copies the outer container but retains references to
its nested objects. A deep copy recursively copies nested objects.

### 21. What are Python decorators?

**Answer:** Decorators wrap or replace functions and add behavior. FastAPI uses
decorators such as `@app.get()` to register route handlers.

### 22. Explain inheritance and polymorphism.

**Answer:** Inheritance allows a class to reuse or extend another class.
Polymorphism lets different classes provide implementations for an interface or
method. It makes code support common behavior through different implementations.

### 23. What is the Global Interpreter Lock?

**Answer:** The GIL allows only one native thread to execute Python bytecode at
a time in standard CPython. Threads help with some waiting tasks, but CPU-bound
work often benefits from processes or an appropriate async or native design.

### 24. What is the difference between synchronous and asynchronous code?

**Answer:** Synchronous functions stop and wait for an operation. Asynchronous
functions can yield control while waiting. FastAPI supports `async def`, although
this project uses synchronous route functions and a blocking database connector.

### 25. What is dependency injection?

**Answer:** Dependency injection provides required objects to functions instead
of creating them inside. FastAPI uses `Depends(get_connection)` so route
functions receive a managed MySQL connection.

### 26. What is Pydantic used for?

**Answer:** Pydantic validates, parses, and serializes data using Python classes
with typed fields. FastAPI uses Pydantic to validate request bodies and response
models.

### 27. What is REST?

**Answer:** REST is an architectural style for network APIs based on resources,
HTTP methods, and representations. This API represents users as JSON resources
and uses GET, POST, PUT, and DELETE operations.

### 28. What HTTP status codes are commonly used?

**Answer:** `200` means success, `201` means a resource was created, `204` means
success without a response body, `404` means the resource was not found, and
`500` means an unexpected server error. This project also explicitly uses `409`,
`422`, and `503`.

### 29. What is SQL injection?

**Answer:** SQL injection occurs when untrusted input changes SQL structure.
It is prevented by parameterized queries or validated query builders, never by
simply checking or concatenating text in the SQL string.

### 30. What is a primary key?

**Answer:** A primary key uniquely identifies each row and cannot be null.
The `users.id` column is an auto-incrementing primary key.

### 31. What is a foreign key?

**Answer:** A foreign key references a primary or unique key in another table
and maintains a relationship between tables. This project has one table, so it
does not currently demonstrate a foreign key.

### 32. What is an index?

**Answer:** An index is a database structure that speeds up searches and filters.
Primary keys and unique constraints are commonly backed by indexes.

### 33. What is database transaction handling?

**Answer:** A transaction groups changes into an atomic operation. This project
commits successful writes and rolls back failed inserts or updates.

### 34. What is hashing versus encryption?

**Answer:** Hashing is a one-way transformation used to verify passwords.
Encryption is designed to protect data that must later be decrypted. Password
storage should use a password hashing algorithm, not reversible encryption.

### 35. What is Argon2?

**Answer:** Argon2 is a memory-hard password hashing algorithm. It is resistant
to many brute-force approaches and is the recommended default in this project's
`pwdlib` setup.

### 36. What is a virtual environment?

**Answer:** A virtual environment is an isolated Python dependency directory.
It prevents project packages and versions from conflicting with the system or
other projects.

### 37. What is the difference between package and module?

**Answer:** A module is a Python file or importable unit. A package is a
directory containing modules.

### 38. What is `__name__ == "__main__"` used for?

**Answer:** It identifies code that should run only when a file is executed
directly, not when imported by another module.

### 39. What is exception handling?

**Answer:** Exception handling uses `try`, `except`, `else`, and `finally` to
respond to runtime errors safely. This project catches MySQL and integrity
errors and converts them into HTTP responses.

### 40. What is the difference between `PUT` and `POST`?

**Answer:** `POST` is typically used to create a subordinate resource. `PUT`
represents replacement of a known resource at an identified URI.

### 41. What is the frontend DOM?

**Answer:** The DOM is the browser's in-memory representation of an HTML
document. JavaScript uses DOM methods to find elements, change content, and
attach event handlers.

### 42. What is an event listener?

**Answer:** An event listener is a function registered for a browser event.
This project listens for form submission, table clicks, refresh clicks, and
cancel clicks.

### 43. What is the difference between `GET` and `POST`?

**Answer:** `GET` requests a representation and has no request body in normal
use. `POST` submits data to create or process a resource.

### 44. What is normalization?

**Answer:** Normalization organizes tables to reduce duplication and update
anomalies. The first normal-form rules include storing one value per field and
using a primary key.

### 45. What is a unique constraint?

**Answer:** A unique constraint prevents duplicate values in a column. In this
project, two users cannot have the same `emailId`.

### 46. What is connection pooling?

**Answer:** Connection pooling keeps reusable database connections available
instead of opening and closing a connection for every operation. It can improve
performance in applications with many requests.

### 47. How would you test this application?

**Answer:** Test Pydantic models, route responses, database behavior, and
frontend actions. FastAPI's TestClient can test HTTP routes, while a temporary
test database or mocked connection can isolate database tests. Browser tests can
verify create, edit, delete, and error states.

### 48. Why should sensitive values not be stored in code?

**Answer:** Source control and logs can expose credentials. Environment variables
and a secrets manager keep sensitive values outside source code and allow
different values per environment.

### 49. What is Uvicorn?

**Answer:** Uvicorn is an ASGI server that runs FastAPI applications and serves
HTTP requests. It is suitable for development and can be placed behind a reverse
proxy in deployment.

### 50. What is ASGI?

**Answer:** ASGI is the asynchronous server interface for Python web applications.
It defines communication between an application such as FastAPI and a server such
as Uvicorn.

## Common Coding Snippets

### Python: filter a list

```python
users = [
    {"name": "Ada", "active": True},
    {"name": "Grace", "active": False},
]

active_users = [user for user in users if user["active"]]
```

### Python: reverse a string

```python
text = "Ada Lovelace"
reversed_text = text[::-1]
```

### Python: check for a palindrome

```python
def is_palindrome(value):
    normalized = value.lower().replace(" ", "")
    return normalized == normalized[::-1]
```

### JavaScript: handle a Fetch request

```javascript
async function loadUsers() {
  const response = await fetch("/api/users");

  if (!response.ok) {
    throw new Error("Could not load users");
  }

  return response.json();
}
```

### JavaScript: prevent form submission refresh

```javascript
form.addEventListener("submit", (event) => {
  event.preventDefault();
});
```

## Interview Project Demo Checklist

1. Explain the architecture and project folders.
2. Start MySQL and Uvicorn.
3. Open the browser UI.
4. Create a user.
5. Edit the user.
6. Refresh the list.
7. Delete the user.
8. Open `/docs` and demonstrate the API.
9. Show request validation and duplicate-email handling.
10. Explain password hashing and parameterized SQL.
