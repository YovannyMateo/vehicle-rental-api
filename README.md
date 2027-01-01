# Vehicle Rental API

REST API developed with Python, FastAPI and SQLAlchemy
for managing vehicles and rentals.

The project includes JWT authentication, role-based
permissions, rental availability validation and
automated testing with pytest.

## Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy
- PostgreSQL (main database)
- SQLite (automated testing)
- psycopg 3
- Alembic
- Pydantic
- JWT authentication (python-jose)
- bcrypt
- pytest
- HTTPX
- python-dotenv

## Features

### Authentication and Authorization
- User registration and login.
- JWT-based authentication.
- Role-based access control (admin and customer).
- Protected endpoints.

### Vehicle Management
- Create vehicles (admin only).
- List and retrieve vehicles.
- Update vehicle information using PUT and PATCH.
- Soft-delete vehicles using the active field.
- Reactivate inactive vehicles.
- Filter vehicles by active and inactive status.
- Restrict inactive vehicle visibility for customers.

### Rental Management
- Create vehicle rentals.
- Retrieve rentals by ID.
- List rentals with role-based access control.
- Update rental dates using PUT and PATCH.
- Delete rentals according to user permissions.
- Prevent overlapping reservations.
- Enforce a minimum rental duration of 72 hours.
- Block rental creation and updates for inactive or unavailable vehicles.
- Filter rentals by current, upcoming and historical status.

### Testing
- Automated tests using pytest and FastAPI TestClient.
- Separate SQLite database for testing.
- Automatic database cleanup between tests.
- Authentication, authorization and business-rule tests.

## Installation and Setup

### Requirements

- Python 3.11
- Git
- pip

### 1. Clone the repository

git clone YOUR_REPOSITORY_URL

cd AuthApi

### 2. Create a virtual environment

python -m venv venv

### 3. Activate the virtual environment

Windows PowerShell:

.\venv\Scripts\Activate.ps1

### 4. Install dependencies

python -m pip install -r requirements.txt

### 5. Configure environment variables

Create a file named .env in the project root.

Use .env.example as a reference.

Generate a secure JWT secret:

python -c "import secrets; print(secrets.token_hex(32))"

Add the generated value to .env:

SECRET_KEY=YOUR_GENERATED_SECRET_KEY

Never commit your .env file to Git.

### PostgreSQL Configuration

This project uses PostgreSQL as its main database.

1. Install PostgreSQL.
2. Create a database user.
3. Create a database owned by that user.
4. Configure DATABASE_URL in the .env file.

Example:

DATABASE_URL=postgresql+psycopg://rentcar_user:YOUR_PASSWORD@localhost:5432/rentcar_db

If the password contains special characters, URL-encode it.

Never commit database credentials to Git.

### 6. Set up the database

This project uses PostgreSQL and Alembic for database migrations.
SQLite is used for automated testing.

The PostgreSQL database must be created before applying migrations.
Database credentials are configured through environment variables.

To create the database and apply all migrations, run:

alembic upgrade head

To check the current database revision:

alembic current

To verify that the database schema matches the SQLAlchemy models:

alembic check

### Create the Initial Administrator

After applying the database migrations, create the first
administrator account by running:

python create_admin.py

The script will ask for a username and password.

For security reasons, it only creates an administrator
if no administrator account already exists.

The password is securely hashed using bcrypt.

If an administrator already exists, the script exits
without creating another account.

### 7. Run the API

Start the development server from the project root:

python -m uvicorn app.main:app --reload

The API will be available at:

http://127.0.0.1:8000

### API Documentation

FastAPI automatically generates interactive API documentation.

Swagger UI:

http://127.0.0.1:8000/docs

ReDoc:

http://127.0.0.1:8000/redoc

You can use Swagger UI to test endpoints, register users,
log in and send authenticated requests.

To stop the development server, press Ctrl + C
in the terminal.

## Running Tests

The project includes 64 automated tests using pytest.

Tests cover:

- User registration and authentication.
- JWT validation and expiration.
- Role-based permissions.
- Vehicle creation, updates, deactivation and reactivation.
- Rental creation and date validation.
- Minimum rental duration of 72 hours.
- Overlapping rental prevention.
- Rental updates using PUT and PATCH.
- Rental deletion permissions.
- Rental and vehicle status filters.
- Secure initial administrator creation.
- Prevention of duplicate administrator creation.
- Password hashing and verification using bcrypt.

### Run all tests

From the project root, execute:

python -m pytest

### Run tests with detailed output

python -m pytest -v

### Run tests for a specific module

Authentication:

python -m pytest tests/test_auth.py

Vehicles:

python -m pytest tests/test_vehicle.py

Rentals:

python -m pytest tests/test_rental.py

### Test Database

Tests use a separate SQLite database named test.db.

The database is automatically reset between tests
using pytest fixtures.

The production/development database rentcar.db
is not used by the tests.

