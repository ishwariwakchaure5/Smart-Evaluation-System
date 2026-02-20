STEP 1: Start Backend Server
----------------------------
Open Terminal and run:

  cd /Users/saiwatile/Desktop/EDAI
  source venv/bin/activate
  cd backend
  python3 __init__.py

You should see:
  * Running on http://127.0.0.1:5000

KEEP THIS TERMINAL OPEN!


STEP 2: Start Frontend Server
-----------------------------
Open a NEW Terminal window and run:

  cd /Users/saiwatile/Desktop/EDAI/frontend
  python3 -m http.server 8000

You should see:
  Serving HTTP on :: port 8000

KEEP THIS TERMINAL OPEN!


STEP 3: Open in Browser
------------------------
Go to:
  http://localhost:8000/index.html        (Dashboard)
  http://localhost:8000/evaluation.html  (Evaluation)




Test backend:
  curl -X POST http://localhost:5000/api/system_check

Should return JSON with "status": "success"



