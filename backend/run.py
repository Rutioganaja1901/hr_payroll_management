
from app import create_app

app = create_app()

if __name__ == "__main__":
    # MongoEngine doesn't need create_all() like SQLAlchemy
    # Collections are created automatically when first document is inserted
    print("Starting Flask app with MongoDB...")
    app.run(debug=True)
