from flask import Blueprint, request, jsonify, current_app
from models import User, RoleEnum
from schemas import LoginSchema, UserSchema
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from mongoengine import NotUniqueError, DoesNotExist
import traceback

auth_bp = Blueprint("auth_bp", __name__, url_prefix="/api/auth")

@auth_bp.route("/register", methods=["POST"])
def register():
    try:
        data = request.json
        if not data:
            return jsonify({"msg": "No JSON data provided"}), 400
        
        name = data.get("name")
        email = data.get("email")
        password = data.get("password")
        role = data.get("role", "employee")
        
        if not name or not email or not password:
            return jsonify({"msg": "Missing required fields: name, email, password"}), 400
        
        # Check if user exists
        try:
            User.objects.get(email=email)
            return jsonify({"msg": "Email already exists"}), 400
        except DoesNotExist:
            pass  # Good, email doesn't exist yet
        
        user = User(name=name, email=email, role=RoleEnum(role))
        user.set_password(password)
        user.save()
        
        return jsonify({"msg": "User registered successfully", "user_id": str(user.id)}), 201
    except NotUniqueError:
        return jsonify({"msg": "Email already exists"}), 400
    except ValueError as e:
        return jsonify({"msg": f"Invalid role: {str(e)}"}), 400
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        return jsonify({"msg": "Registration failed", "error": error_msg}), 500

@auth_bp.route("/login", methods=["POST"])
def login():
    try:
        data = request.json
        schema = LoginSchema()
        errors = schema.validate(data)
        if errors:
            return jsonify(errors), 400
        email = data["email"]
        password = data["password"]
        
        user = User.objects.get(email=email)
        if not user.check_password(password):
            return jsonify({"msg": "Invalid credentials"}), 401
            
        token = create_access_token(identity={"id": str(user.id), "role": user.role.value})
        user_schema = UserSchema()
        return jsonify({"access_token": token, "user": user_schema.dump(user)}), 200
    except DoesNotExist:
        return jsonify({"msg": "Invalid credentials"}), 401
    except Exception as e:
        traceback.print_exc()
        return jsonify({"msg": "Login failed", "error": str(e)}), 500

@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    try:
        ident = get_jwt_identity()
        user = User.objects.get(id=ident["id"])
        if not user:
            return jsonify({"msg": "User not found"}), 404
        from schemas import UserSchema
        return jsonify(UserSchema().dump(user))
    except DoesNotExist:
        return jsonify({"msg": "User not found"}), 404
    except Exception as e:
        traceback.print_exc()
        return jsonify({"msg": "Error retrieving user", "error": str(e)}), 500
