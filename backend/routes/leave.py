from flask import Blueprint, request, jsonify
from models import LeaveRequest
from mongoengine import DoesNotExist
from datetime import datetime
import traceback

leave_bp = Blueprint("leave_bp", __name__, url_prefix="/api/leave")

@leave_bp.route("/apply", methods=["POST"])
def apply_leave():
    try:
        data = request.json
        if not data:
            return jsonify({"msg": "No JSON data provided"}), 400
        
        user_id = data.get("user_id")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        
        if not user_id or not start_date or not end_date:
            return jsonify({"msg": "Missing required fields: user_id, start_date, end_date"}), 400
        
        lr = LeaveRequest(
            user_id=user_id,
            start_date=datetime.fromisoformat(start_date).date(),
            end_date=datetime.fromisoformat(end_date).date(),
            reason=data.get("reason", "")
        )
        lr.save()
        return jsonify({"msg": "Leave request applied successfully", "id": str(lr.id)}), 201
    except Exception as e:
        traceback.print_exc()
        return jsonify({"msg": "Error applying leave", "error": str(e)}), 500

@leave_bp.route("/<lr_id>/decide", methods=["POST"])
def decide(lr_id):
    try:
        data = request.json  # expects {"status":"approved" or "rejected"}
        if not data or "status" not in data:
            return jsonify({"msg": "Missing status field"}), 400
        
        lr = LeaveRequest.objects.get(id=lr_id)
        if not lr:
            return jsonify({"msg": "Leave request not found"}), 404
        lr.status = data["status"]
        lr.save()
        return jsonify({"msg": "Leave request updated successfully"}), 200
    except DoesNotExist:
        return jsonify({"msg": "Leave request not found"}), 404
    except Exception as e:
        traceback.print_exc()
        return jsonify({"msg": "Error updating leave request", "error": str(e)}), 500
