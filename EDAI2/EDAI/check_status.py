"""
Quick status checker for NeuroEval system
"""
import requests
import sys
from pymongo import MongoClient

print("=" * 60)
print("NeuroEval System Status Check")
print("=" * 60)

# Check MongoDB
print("\n1. Checking MongoDB...")
try:
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=3000)
    client.server_info()
    db = client['neuroeval']
    session_count = db.sessions.count_documents({})
    print(f"   ✓ MongoDB is running")
    print(f"   ✓ Database: neuroeval")
    print(f"   ✓ Sessions in database: {session_count}")
except Exception as e:
    print(f"   ✗ MongoDB connection failed: {e}")
    print("   → Start MongoDB service or run 'mongod'")

# Check Backend API
print("\n2. Checking Backend API...")
try:
    response = requests.post('http://localhost:5050/api/system_check', timeout=3)
    if response.status_code == 200:
        data = response.json()
        print(f"   ✓ Backend API is running on port 5050")
        print(f"   ✓ Database: {data.get('database', 'unknown')}")
        print(f"   ✓ ML Models: {'ready' if data.get('models_ready') else 'not ready (optional)'}")
    else:
        print(f"   ✗ Backend returned status code: {response.status_code}")
except requests.exceptions.ConnectionError:
    print(f"   ✗ Backend API not responding on port 5050")
    print("   → Start backend: python EDAI/backend/__init__.py")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Check Frontend
print("\n3. Checking Frontend Server...")
try:
    response = requests.get('http://localhost:8000/index.html', timeout=3)
    if response.status_code == 200:
        print(f"   ✓ Frontend is running on port 8000")
    else:
        print(f"   ✗ Frontend returned status code: {response.status_code}")
except requests.exceptions.ConnectionError:
    print(f"   ✗ Frontend not responding on port 8000")
    print("   → Start frontend: python -m http.server 8000 (in EDAI/frontend)")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Get sessions list
print("\n4. Available Sessions...")
try:
    response = requests.get('http://localhost:5050/api/sessions', timeout=3)
    if response.status_code == 200:
        data = response.json()
        sessions = data.get('sessions', [])
        if sessions:
            print(f"   ✓ Found {len(sessions)} session(s):")
            for i, session in enumerate(sessions[:5], 1):
                status_icon = "✓" if session.get('status') == 'completed' else "⏳"
                candidate = session.get('candidate_id', 'Unknown')[:30]
                session_id = session.get('session_id', 'Unknown')[:20]
                print(f"      {status_icon} {candidate}... ({session_id}...)")
            if len(sessions) > 5:
                print(f"      ... and {len(sessions) - 5} more")
        else:
            print(f"   ⚠ No sessions found")
            print("   → Create demo session: python EDAI/backend/create_demo_session.py")
except Exception as e:
    print(f"   ✗ Could not fetch sessions: {e}")

# Summary
print("\n" + "=" * 60)
print("Quick Links:")
print("=" * 60)
print("Dashboard:  http://localhost:8000/index.html")
print("Demo:       http://localhost:8000/demo.html")
print("Evaluation: http://localhost:8000/evaluation.html")
print("API:        http://localhost:5050/api/system_check")
print("=" * 60)
