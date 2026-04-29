# BookSaw Boutique

BookSaw Boutique is a premium, curated digital bookstore application designed with an "Elite Luxury" aesthetic. It features a robust Flask-based backend, a database, and a highly responsive frontend experience.

## Prerequisites

- Python 3.9+ 
- Node.js (if you wish to build the frontend/chatbot components)

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd booksaw-2.0
   ```

2. **Set up Python Virtual Environment:**
   ```bash
   python -m venv .venv
   ```

3. **Activate the Virtual Environment:**
   - On Windows:
     ```bash
     .venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source .venv/bin/activate
     ```

4. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Environment Variables:**
   - Copy `.env.example` to `.env` and fill in the required details:
     ```bash
     cp .env.example .env
     ```

6. **Run the Application:**
   ```bash
   python app.py
   ```
   (Alternatively, use `flask run` or `gunicorn wsgi:app` for production).

7. **Access the App:**
   Open your browser and navigate to `http://localhost:5000` (or the port specified in your console).

## Overview
For more details about the technical architecture and database schema, see `PROJECT_OVERVIEW.md`.
