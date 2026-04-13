"""
Booksaw Boutique: WSGI Entry Point
Initializes the Flask application for production deployment (e.g., Gunicorn).
"""
from app import app

if __name__ == "__main__":
    app.run()
