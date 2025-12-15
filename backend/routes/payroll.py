from flask import Blueprint, request, jsonify, current_app, send_file
from models import Payroll, User
from mongoengine import DoesNotExist
from utils.payslip import generate_payslip
import os
import traceback

payroll_bp = Blueprint("payroll_bp", __name__, url_prefix="/api/payroll")

@payroll_bp.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.json
        if not data:
            return jsonify({"msg": "No JSON data provided"}), 400
        
        user_id = data.get("user_id")
        month = data.get("month")
        
        if not user_id or not month:
            return jsonify({"msg": "Missing required fields: user_id, month"}), 400
        
        user = User.objects.get(id=user_id)
        if not user:
            return jsonify({"msg": "User not found"}), 404
        
        gross = user.salary
        taxes = gross * 0.1  # placeholder tax
        net = gross - taxes
        payroll = Payroll(user_id=user_id, month=month, gross_amount=gross, taxes=taxes, net_amount=net)
        payroll.save()
        
        # generate pdf
        out_dir = os.path.join(current_app.config.get('UPLOAD_FOLDER', 'uploads'), "payslips")
        os.makedirs(out_dir, exist_ok=True)
        path = generate_payslip({
            "user_id": user_id,
            "month": month,
            "gross_amount": gross,
            "taxes": taxes,
            "net_amount": net
        }, out_dir)
        payroll.payslip_path = path
        payroll.save()
        return jsonify({"msg": "Payroll generated successfully", "payslip_path": path}), 201
    except DoesNotExist:
        return jsonify({"msg": "User not found"}), 404
    except Exception as e:
        traceback.print_exc()
        return jsonify({"msg": "Error generating payroll", "error": str(e)}), 500

@payroll_bp.route("/download/<payroll_id>", methods=["GET"])
def download(payroll_id):
    try:
        p = Payroll.objects.get(id=payroll_id)
        if not p or not p.payslip_path:
            return jsonify({"msg": "Payslip not found"}), 404
        if not os.path.exists(p.payslip_path):
            return jsonify({"msg": "File not found on server"}), 404
        return send_file(p.payslip_path, as_attachment=True)
    except DoesNotExist:
        return jsonify({"msg": "Payroll record not found"}), 404
    except Exception as e:
        traceback.print_exc()
        return jsonify({"msg": "Error downloading payslip", "error": str(e)}), 500
