from datetime import datetime, timezone
from pathlib import Path
import json

from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import BadRequest, HTTPException


app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
COURSES_FILE = BASE_DIR / "courses.json"
VALID_STATUSES = {"Not Started", "In Progress", "Completed"}


def make_response(success, status_code=200, data=None, message=None, error=None):
    """Return every API response with the same JSON shape."""
    payload = {"success": success}
    if data is not None:
        payload["data"] = data
    if message is not None:
        payload["message"] = message
    if error is not None:
        payload["error"] = error
    return jsonify(payload), status_code


def ensure_courses_file():
    if not COURSES_FILE.exists():
        COURSES_FILE.write_text("[]", encoding="utf-8")


def load_courses():
    ensure_courses_file()
    with COURSES_FILE.open("r", encoding="utf-8") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError:
            data = []

    if not isinstance(data, list):
        data = []
    return data


def save_courses(courses):
    with COURSES_FILE.open("w", encoding="utf-8") as file:
        json.dump(courses, file, indent=2)


def get_json_body():
    data = request.get_json(silent=True)
    if data is None:
        raise BadRequest("Request body must be valid JSON.")
    if not isinstance(data, dict):
        raise BadRequest("JSON body must be an object.")
    return data


def validate_course_payload(data, is_create=True):
    errors = {}
    required_fields = ["name", "description", "target_date"]
    if not is_create:
        required_fields.append("status")

    for field in required_fields:
        value = data.get(field)
        if value is None:
            errors[field] = f"{field} is required."
        elif not isinstance(value, str) or not value.strip():
            errors[field] = f"{field} must be a non-empty string."

    if is_create and "status" not in data:
        status = "Not Started"
    else:
        status = data.get("status")
        if not isinstance(status, str) or not status.strip():
            errors["status"] = "status must be a non-empty string."
        elif status not in VALID_STATUSES:
            errors["status"] = (
                'status must be one of: "Not Started", "In Progress", "Completed".'
            )

    target_date = data.get("target_date")
    if isinstance(target_date, str) and target_date.strip():
        try:
            parsed_date = datetime.strptime(target_date, "%Y-%m-%d")
            if parsed_date.strftime("%Y-%m-%d") != target_date:
                errors["target_date"] = "target_date must be in YYYY-MM-DD format."
        except ValueError:
            errors["target_date"] = "target_date must be in YYYY-MM-DD format."

    if errors:
        return None, errors

    return {
        "name": data["name"].strip(),
        "description": data["description"].strip(),
        "target_date": data["target_date"].strip(),
        "status": status,
    }, None


def find_course(courses, course_id):
    for course in courses:
        if course.get("id") == course_id:
            return course
    return None


@app.route("/api/courses", methods=["POST"])
def create_course():
    data = get_json_body()
    cleaned_data, errors = validate_course_payload(data, is_create=True)
    if errors:
        return make_response(False, 400, error={"message": "Validation failed.", "details": errors})

    courses = load_courses()
    next_id = max((course.get("id", 0) for course in courses), default=0) + 1
    course = {
        "id": next_id,
        **cleaned_data,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    courses.append(course)
    save_courses(courses)
    return make_response(True, 201, data=course, message="Course created successfully.")


@app.route("/api/courses", methods=["GET"])
def get_courses():
    return make_response(True, data=load_courses())


@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    course = find_course(load_courses(), course_id)
    if course is None:
        return make_response(False, 404, error={"message": "Course not found."})
    return make_response(True, data=course)


@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    data = get_json_body()
    cleaned_data, errors = validate_course_payload(data, is_create=False)
    if errors:
        return make_response(False, 400, error={"message": "Validation failed.", "details": errors})

    courses = load_courses()
    course = find_course(courses, course_id)
    if course is None:
        return make_response(False, 404, error={"message": "Course not found."})

    course.update(cleaned_data)
    save_courses(courses)
    return make_response(True, data=course, message="Course updated successfully.")


@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    courses = load_courses()
    course = find_course(courses, course_id)
    if course is None:
        return make_response(False, 404, error={"message": "Course not found."})

    remaining_courses = [item for item in courses if item.get("id") != course_id]
    save_courses(remaining_courses)
    return make_response(True, message=f"Course {course_id} deleted successfully.")


@app.errorhandler(400)
def handle_bad_request(error):
    message = getattr(error, "description", "Bad request.")
    return make_response(False, 400, error={"message": message})


@app.errorhandler(404)
def handle_not_found(error):
    return make_response(False, 404, error={"message": "Resource not found."})


@app.errorhandler(405)
def handle_method_not_allowed(error):
    return make_response(False, 405, error={"message": "Method not allowed."})


@app.errorhandler(500)
def handle_internal_server_error(error):
    return make_response(False, 500, error={"message": "Internal server error."})


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    if isinstance(error, HTTPException):
        return error
    app.logger.exception("Unexpected error: %s", error)
    return make_response(False, 500, error={"message": "Internal server error."})


if __name__ == "__main__":
    ensure_courses_file()
    app.run(host="localhost", port=5000)
