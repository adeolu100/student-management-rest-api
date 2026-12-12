# Student Management REST API

A RESTful API built with Python and Flask for managing student records.

This project allows users to:
- Register new students.
- Retrieve all students.
- Retrieve a student by ID.
- Update student information.
- Delete student records.

The API uses SQLite for data storage, Marshmallow for data validation, Bearer Token Authentication for security, and Swagger UI for API documentation.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/adeolu100/YOUR_REPOSITORY.git
```

### 2. Navigate into the project folder

```bash
cd PYTHON-RESTAPI
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows:**
```powershell
venv\Scripts\activate
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

The API will run at:

http://127.0.0.1:5000

### 7. Open Swagger documentation

http://127.0.0.1:5000/apidocs/

## API Endpoints

All endpoints require Bearer Token Authentication.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/students` | Retrieve all students |
| GET | `/students/<student_id>` | Retrieve a student by ID |
| POST | `/students` | Register a new student |
| PUT | `/students/<student_id>` | Update student information |
| DELETE | `/students/<student_id>` | Delete a student |

## Authentication

The API uses Bearer Token Authentication.

For testing, use the following token:

```text
my_secret_token
```

Include it in the Authorization header:

```text
Authorization: Bearer my_secret_token
```

**Note:** The token is hardcoded for demonstration purposes. A production application should use securely generated tokens and environment-based secrets.

## Example Request

### Register a student

```json
{
  "name": "Samuel",
  "course": "Python"
}
```

### Example successful response

```json
{
  "message": "Student added successfully",
  "student": {
    "id": 1,
    "name": "Samuel",
    "course": "Python"
  }
}
```
