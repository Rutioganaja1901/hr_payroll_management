from mongoengine import connect
from flask_jwt_extended import JWTManager

db = None  # Will be initialized in app.py
jwt = JWTManager()

def init_mongodb(mongodb_uri, db_name='hr_payroll'):
    """Initialize MongoDB connection"""
    global db
    db = connect(
        db=db_name,
        host=mongodb_uri,
        connect=False,  # Lazy connection
    )
    return db
