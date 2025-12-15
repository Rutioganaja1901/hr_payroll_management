from flask import Blueprint, request, jsonify, current_app
from models import Attendance, User
from mongoengine import DoesNotExist
from datetime import datetime, date
from utils.face_utils import get_face_encoding, compare_encodings, FACE_LIB_AVAILABLE
import os

attendance_bp = Blueprint("attendance_bp", __name__, url_prefix="/api/attendance")

@attendance_bp.route("/mark", methods=["POST"])
def mark_attendance():
    """Mark attendance with employee_id and status"""
    try:
        try:
            data = request.json
        except Exception as json_error:
            return jsonify({"msg": "Invalid JSON format in request body", "error": str(json_error)}), 400
        
        if not data:
            return jsonify({"msg": "No JSON data provided"}), 400
        
        employee_id = data.get("employee_id")
        status = data.get("status")  # "check_in" or "check_out"
        
        if not employee_id or not status:
            return jsonify({"msg": "Missing required fields: employee_id, status"}), 400
        
        # Check if user exists
        try:
            user = User.objects.get(id=employee_id)
        except DoesNotExist:
            return jsonify({"msg": "User not found"}), 404
        
        now = datetime.utcnow()
        today = date.today()
        
        if status.lower() == "check_in":
            # Create new attendance record for check-in
            att = Attendance(user_id=str(user.id), check_in=now, method="manual", date=today)
            att.save()
            return jsonify({"msg": "Checked in successfully", "attendance_id": str(att.id)}), 201
        
        elif status.lower() == "check_out":
            # Find today's attendance record for this user (without check_out yet)
            try:
                att = Attendance.objects(user_id=str(user.id), date=today, check_out__exists=False).first()
                if not att:
                    return jsonify({"msg": "No check-in record found for today"}), 400
                att.check_out = now
                att.save()
                return jsonify({"msg": "Checked out successfully", "attendance_id": str(att.id)}), 200
            except Exception as e:
                return jsonify({"msg": "Error finding check-in record", "error": str(e)}), 400
        
        else:
            return jsonify({"msg": "Invalid status. Use 'check_in' or 'check_out'"}), 400
            
    except DoesNotExist:
        return jsonify({"msg": "User not found"}), 404
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"msg": "Error marking attendance", "error": str(e)}), 500

@attendance_bp.route("/qr-checkin", methods=["POST"])
def qr_checkin():
    try:
        try:
            data = request.json
        except Exception as json_error:
            return jsonify({"msg": "Invalid JSON format in request body", "error": str(json_error)}), 400
        
        token = data.get("token")
        user = User.objects.get(qr_token=token)
        if not user:
            return jsonify({"msg": "Invalid token"}), 400
        # create attendance record
        att = Attendance(user_id=str(user.id), check_in=datetime.utcnow(), method="qr", date=date.today())
        att.save()
        return jsonify({"msg": "Checked in successfully", "attendance_id": str(att.id)}), 201
    except DoesNotExist:
        return jsonify({"msg": "Invalid token"}), 400
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"msg": "Error during QR check-in", "error": str(e)}), 500

@attendance_bp.route("/face-checkin/<user_id>", methods=["POST"])
def face_checkin(user_id):
    """Check-in using face recognition"""
    try:
        # Accepts form-data file 'file' (image)
        f = request.files.get("file")
        if not f:
            return jsonify({"msg": "File missing"}), 400
        
        user = User.objects.get(id=user_id)
        if not user or not user.face_encoding_path:
            return jsonify({"msg": "User or face not registered"}), 404
        
        # Save uploaded image temporarily
        tmp_path = os.path.join(current_app.config.get('UPLOAD_FOLDER', 'uploads'), "tmp_upload.jpg")
        os.makedirs(os.path.dirname(tmp_path), exist_ok=True)
        f.save(tmp_path)
        
        if not FACE_LIB_AVAILABLE:
            return jsonify({"msg": "Face recognition library not available on server"}), 500
        
        try:
            stored_enc = get_face_encoding(user.face_encoding_path)
            live_enc = get_face_encoding(tmp_path)
            if stored_enc is None or live_enc is None:
                return jsonify({"msg": "No face detected"}), 400
            matched = compare_encodings(stored_enc, live_enc)
            if not matched:
                return jsonify({"msg": "Face mismatch"}), 401
            att = Attendance(user_id=str(user.id), check_in=datetime.utcnow(), method="face", date=date.today())
            att.save()
            return jsonify({"msg": "Checked in successfully", "attendance_id": str(att.id)}), 201
        finally:
            try:
                os.remove(tmp_path)
            except:
                pass
    except DoesNotExist:
        return jsonify({"msg": "User not found"}), 404
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"msg": "Error during face check-in", "error": str(e)}), 500

@attendance_bp.route("/checkout/<attendance_id>", methods=["POST"])
def checkout(attendance_id):
    try:
        att = Attendance.objects.get(id=attendance_id)
        if not att:
            return jsonify({"msg": "Attendance record not found"}), 404
        att.check_out = datetime.utcnow()
        att.save()
        return jsonify({"msg": "Checked out successfully"}), 200
    except DoesNotExist:
        return jsonify({"msg": "Attendance record not found"}), 404
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"msg": "Error during checkout", "error": str(e)}), 500
