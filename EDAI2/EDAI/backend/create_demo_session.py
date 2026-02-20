"""
Create a demo session with sample data for testing the dashboard
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from pymongo import MongoClient
from datetime import datetime
import uuid

# Connect to MongoDB
try:
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
    client.server_info()  # Force connection
    db = client['neuroeval']
    print("✓ Connected to MongoDB")
except Exception as e:
    print(f"✗ MongoDB connection failed: {e}")
    print("\nPlease ensure MongoDB is running:")
    print("  - Windows: Start MongoDB service or run 'mongod' in a terminal")
    print("  - Mac: brew services start mongodb-community")
    print("  - Linux: sudo systemctl start mongod")
    sys.exit(1)

# Create a demo session
session_id = str(uuid.uuid4())
candidate_id = "demo_candidate_001"

session_data = {
    "session_id": session_id,
    "candidate_id": candidate_id,
    "started_at": datetime.utcnow(),
    "ended_at": datetime.utcnow(),
    "status": "completed",
    "chunks_received": 6,
    "total_duration": 30.0,
    "metadata": {
        "demo": True,
        "description": "Demo session with sample data"
    }
}

# Insert session
db.sessions.insert_one(session_data)
print(f"✓ Created demo session: {session_id}")
print(f"  Candidate ID: {candidate_id}")

# Now generate sample data
print("\nGenerating sample analysis data...")
from generate_sample_data import generate_sample_data

if generate_sample_data(session_id):
    print(f"\n{'='*60}")
    print("✅ DEMO SESSION READY!")
    print(f"{'='*60}")
    print(f"\nSession ID: {session_id}")
    print(f"\nOpen the dashboard and select this session from the dropdown:")
    print(f"  http://localhost:8000/index.html")
    print(f"\nOr use this direct link:")
    print(f"  http://localhost:8000/index.html?session={session_id}")
    print(f"\n{'='*60}")
else:
    print("\n✗ Failed to generate sample data")
    sys.exit(1)
