#!/bin/bash
echo "Setting up environment..."
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
echo "Starting server on http://localhost:8000"
uvicorn main:app --host 0.0.0.0 --port 8000