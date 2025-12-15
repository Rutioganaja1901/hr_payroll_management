from datetime import datetime
import uuid
from mongoengine import Document, StringField, FloatField, DateTimeField, DateField, EnumField
import enum
import bcrypt

class RoleEnum(enum.Enum):
    admin = "admin"
    manager = "manager"
    employee = "employee"

class User(Document):
    meta = {'collection': 'users'}
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    name = StringField(required=True, max_length=120)
    email = StringField(required=True, unique=True, max_length=120)
    password_hash = StringField(required=True, max_length=200)
    role = EnumField(RoleEnum, default=RoleEnum.employee)
    salary = FloatField(default=0.0)
    face_encoding_path = StringField(max_length=300)
    qr_token = StringField(max_length=200)

    def set_password(self, pw):
        self.password_hash = bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()

    def check_password(self, pw):
        return bcrypt.checkpw(pw.encode(), self.password_hash.encode())

class Attendance(Document):
    meta = {'collection': 'attendance'}
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = StringField(required=True)
    check_in = DateTimeField(default=datetime.utcnow)
    check_out = DateTimeField()
    method = StringField(max_length=20)  # 'qr' or 'face'
    date = DateField(default=datetime.utcnow().date())

class LeaveRequest(Document):
    meta = {'collection': 'leave_requests'}
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = StringField(required=True)
    start_date = DateField(required=True)
    end_date = DateField(required=True)
    reason = StringField()
    status = StringField(default="pending")  # pending/approved/rejected

class Payroll(Document):
    meta = {'collection': 'payroll'}
    
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = StringField(required=True)
    month = StringField()  # e.g., "2025-12"
    gross_amount = FloatField(required=True)
    taxes = FloatField(default=0.0)
    net_amount = FloatField(required=True)
    generated_at = DateTimeField(default=datetime.utcnow)
    payslip_path = StringField(max_length=300)
