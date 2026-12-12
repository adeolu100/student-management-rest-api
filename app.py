from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from marshmallow import Schema, fields, validate, ValidationError
from flask_httpauth import HTTPTokenAuth
from flasgger import Swagger

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Student Management API",
        "description": "API for managing student records",
        "version": "1.0"
    },
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Enter: Bearer my_secret_token"
        }
    },
    "security": [
        {
            "Bearer": []
        }
    ]
}

swagger = Swagger(app, template=swagger_template)

auth = HTTPTokenAuth(scheme = "Bearer")
tokens = {
    "my_secret_token": "Adeolu"
}

@auth.verify_token
def verify_token(token):
    return tokens.get(token)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String(100), nullable = False)
    course = db.Column(db.String(100), nullable = False)

class StudentSchema(Schema):
    name = fields.String(
        required = True,
        validate = validate.Length(min = 2, max = 100)
    )
    course = fields.String(
        required = True,
        validate = validate.Length(min = 2, max = 100)
    )

student_schema = StudentSchema()

@app.route("/students", methods=["GET"])
@auth.login_required
def get_students():
    """
    Get all students
    ---
    tags:
      - Students
    responses:
      200:
        description: List of all students
      401:
        description: Unauthorized access
    """
    students = Student.query.all()

    return jsonify({
        "students": [
            {
                "id": student.id,
                "name": student.name,
                "course": student.course
            }
            for student in students
        ]
    })

@app.route("/students/<int:student_id>", methods = ["GET"])
@auth.login_required
def find_student(student_id):
    """
        Find a students
        ---
        tags:
          - Students
        responses:
          200:
            description: Find a students
          404:
            description: Student not found
          401:
            description: Unauthorized access
        """
    student = db.session.get(Student, student_id)
    if student:
        return jsonify({
            "id": student.id,
            "name": student.name,
            "course": student.course
        })
    return jsonify({
        "message": "Student not found"
    }), 404


@app.route("/students", methods=["POST"])
@auth.login_required
def add_student():
    """
    Register a new student
    ---
    tags:
      - Students
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            name:
              type: string
            course:
              type: string
    responses:
      201:
        description: Student added successfully
      400:
        description: Invalid student data
      401:
        description: Unauthorized access
    """
    data = request.get_json()
    try:
        validated_data = student_schema.load(data)
    except ValidationError as error:
        return jsonify({
            "errors": error.messages
        }), 400
    new_student = Student(
        name = validated_data["name"],
        course = validated_data["course"]
    )
    try:
        db.session.add(new_student)
        db.session.commit()

    except Exception as error:
        db.session.rollback()
        return jsonify({
            "error": "Something went wrong",
            "details": str(error)
        }), 500
    return jsonify({
        "message": "Student added successfully",
        "student":  {
            "id": new_student.id,
            "name": new_student.name,
            "course": new_student.course
        }
    }), 201

@app.route("/students/<int:student_id>", methods=["PUT"])
@auth.login_required
def update_student(student_id):
    """
    Update a student's information
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: ID of the student to update
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            name:
              type: string
            course:
              type: string
    responses:
      200:
        description: Student updated successfully
      404:
        description: Student not found
      401:
        description: Unauthorized access
    """
    student = db.session.get(Student, student_id)

    if student:
        data = request.get_json()
        try:
            validated_data = student_schema.load(data, partial = True)
        except ValidationError as error:
            return jsonify({
                "errors": error.messages
            }), 400
        student.name = validated_data.get("name", student.name)
        student.course = validated_data.get("course", student.course)
        try:
          db.session.commit()
        except Exception as error:
            db.session.rollback()
            return jsonify({
              "error": "Failed to update student",
              "details": str(error)
            }), 500

        return jsonify({
            "message": "Student updated successfully",
            "student": {
                "id": student.id,
                "name": student.name,
                "course": student.course
            }
        })

    return jsonify({"message": "Student not found"}), 404

@app.route("/students/<int:student_id>", methods=["DELETE"])
@auth.login_required
def delete_student(student_id):
    """
    Delete a student
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: ID of the student to delete
    responses:
      200:
        description: Student deleted successfully
      404:
        description: Student not found
      401:
        description: Unauthorized access
    """
    student = db.session.get(Student, student_id)

    if student:
        try:
          db.session.delete(student)
          db.session.commit()
        except Exception as error:
            db.session.rollback()
            return jsonify({
                "error": "Failed to delete student",
                "details": str(error)
            }), 500

        return jsonify({
            "message": "Student deleted successfully"
        })

    return jsonify({"message": "Student not found"}), 404

with app.app_context():
    db.create_all()
if __name__ == "__main__":
    app.run(debug = True)