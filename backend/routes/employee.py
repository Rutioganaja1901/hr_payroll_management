from flask import Blueprint, request, jsonify, current_app, send_file
from models import User, RoleEnum
from mongoengine import DoesNotExist
import os
import uuid

employee_bp = Blueprint("employee_bp", __name__, url_prefix="/api/employees")

@employee_bp.route("/", methods=["GET"])
def list_employees():
    try:
        users = User.objects.all()
        return jsonify([{"id": str(u.id), "name": u.name, "email": u.email, "role": u.role.value, "salary": u.salary} for u in users])
    except Exception as e:
        return jsonify({"msg": "Error fetching employees", "error": str(e)}), 500

@employee_bp.route("/", methods=["POST"])
def create_employee():
    try:
        data = request.json
        user = User(name=data["name"], email=data["email"], role=RoleEnum(data.get("role", "employee")), salary=data.get("salary", 0.0))
        user.set_password(data.get("password", "password123"))
        user.qr_token = str(uuid.uuid4())
        user.save()
        return jsonify({"id": str(user.id)}), 201
    except Exception as e:
        return jsonify({"msg": "Error creating employee", "error": str(e)}), 500

@employee_bp.route("/<user_id>/upload-face", methods=["POST"])
def upload_face(user_id):
    try:
        # Accepts file in form-data 'file'
        f = request.files.get("file")
        if not f:
            return jsonify({"msg": "file missing"}), 400
        user = User.objects.get(id=user_id)
        if not user:
            return jsonify({"msg": "user not found"}), 404
        upload_dir = os.path.join(current_app.config.get('UPLOAD_FOLDER', 'uploads'), "face_images")
        os.makedirs(upload_dir, exist_ok=True)
        fname = f"{user.id}_{f.filename}"
        path = os.path.join(upload_dir, fname)
        f.save(path)
        user.face_encoding_path = path
        user.save()
        return jsonify({"msg": "uploaded"})
    except DoesNotExist:
        return jsonify({"msg": "user not found"}), 404
    except Exception as e:
        return jsonify({"msg": "Error uploading face", "error": str(e)}), 500
