"""
Booksaw Boutique Script: main.py
Auxiliary script or logic module.
"""
from firebase_functions import https_fn
from firebase_admin import initialize_app
import os
import sys

# Add the current directory so main.py can import app.py correctly
sys.path.insert(0, os.path.dirname(__file__))

# Initialize Firebase Admin
initialize_app()

# Import the existing Flask app
from app import app

# Expose the Flask app as a Firebase Cloud Function
@https_fn.on_request()
def booksaw(req: https_fn.Request) -> https_fn.Response:
    # Set the root for templates and static files correctly in serverless
    with app.request_context(req.environ):
        return app.full_dispatch_request()
