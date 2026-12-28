import os
import re
from pathlib import Path
from typing import Generator

import mysql.connector
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from mysql.connector import IntegrityError, MySQLConnection
from pwdlib import PasswordHash
from pydantic import BaseModel, ConfigDict, Field, field_validator


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
load_dotenv(BASE_DIR / ".env")

password_hasher = PasswordHash.recommended()


def create_connection() -> MySQLConnection:
    """Open a connection using the settings in the project's .env file."""
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "crud python"),
    )


def get_connection() -> Generator[MySQLConnection, None, None]:
    """Create the table and provide a database connection for one request."""
    connection = None
    try:
        connection = create_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    firstname VARCHAR(100) NOT NULL,
                    lastname VARCHAR(100) NOT NULL,
                    emailId VARCHAR(255) NOT NULL UNIQUE,
                    password VARCHAR(255) NOT NULL
                )
                """
            )
        finally:
            cursor.close()
        yield connection
    except mysql.connector.Error as error:
        if error.errno == 1045:
            detail = (
                "MySQL rejected the configured login (error 1045). Check "
                "MYSQL_USER and MYSQL_PASSWORD in .env, or create a MySQL "
                "account for this app."
            )
        elif error.errno == 1049:
            detail = (
                "The MySQL database 'crud python' does not exist. Create it "
                "and make sure MYSQL_DATABASE in .env matches."
            )
        else:
            detail = (
                "Cannot connect to MySQL. Start MySQL, check the settings in "
                ".env, and make sure the 'crud python' database exists."
            )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
        ) from error
    finally:
        if connection is not None:
            connection.close()


app = FastAPI(
    title="User CRUD API",
    description="A simple REST API and single-page user manager.",
    redirect_slashes=False,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class UserInput(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailId: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("firstname", "lastname")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name fields cannot be blank.")
        return value

    @field_validator("emailId")
    @classmethod
    def clean_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Enter a valid email address.")
        return value


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    firstname: str
    lastname: str
    emailId: str


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/users", response_model=list[UserResponse])
@app.get("/api/users/", response_model=list[UserResponse], include_in_schema=False)
def list_users(connection: MySQLConnection = Depends(get_connection)) -> list[dict]:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, firstname, lastname, emailId FROM users ORDER BY id"
        )
        return cursor.fetchall()
    finally:
        cursor.close()


@app.get("/api/users/{user_id}", response_model=UserResponse)
@app.get(
    "/api/users/{user_id}/",
    response_model=UserResponse,
    include_in_schema=False,
)
def get_user(
    user_id: int, connection: MySQLConnection = Depends(get_connection)
) -> dict:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, firstname, lastname, emailId FROM users WHERE id = %s",
            (user_id,),
        )
        user = cursor.fetchone()
    finally:
        cursor.close()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found.")
    return user


@app.post(
    "/api/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
@app.post(
    "/api/users/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
def create_user(
    user: UserInput, connection: MySQLConnection = Depends(get_connection)
) -> dict:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            INSERT INTO users (firstname, lastname, emailId, password)
            VALUES (%s, %s, %s, %s)
            """,
            (
                user.firstname,
                user.lastname,
                user.emailId,
                password_hasher.hash(user.password),
            ),
        )
        connection.commit()
        user_id = cursor.lastrowid
        cursor.execute(
            "SELECT id, firstname, lastname, emailId FROM users WHERE id = %s",
            (user_id,),
        )
        created_user = cursor.fetchone()
    except IntegrityError as error:
        connection.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email address already exists.",
        ) from error
    finally:
        cursor.close()
    return created_user


@app.put("/api/users/{user_id}", response_model=UserResponse)
@app.put(
    "/api/users/{user_id}/",
    response_model=UserResponse,
    include_in_schema=False,
)
def update_user(
    user_id: int,
    user: UserInput,
    connection: MySQLConnection = Depends(get_connection),
) -> dict:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail="User not found.")

        cursor.execute(
            """
            UPDATE users
            SET firstname = %s, lastname = %s, emailId = %s, password = %s
            WHERE id = %s
            """,
            (
                user.firstname,
                user.lastname,
                user.emailId,
                password_hasher.hash(user.password),
                user_id,
            ),
        )
        connection.commit()
        cursor.execute(
            "SELECT id, firstname, lastname, emailId FROM users WHERE id = %s",
            (user_id,),
        )
        updated_user = cursor.fetchone()
    except IntegrityError as error:
        connection.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email address already exists.",
        ) from error
    finally:
        cursor.close()
    return updated_user


@app.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
@app.delete(
    "/api/users/{user_id}/",
    status_code=status.HTTP_204_NO_CONTENT,
    include_in_schema=False,
)
def delete_user(
    user_id: int, connection: MySQLConnection = Depends(get_connection)
) -> None:
    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found.")
        connection.commit()
    finally:
        cursor.close()
