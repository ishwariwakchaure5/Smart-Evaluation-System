# NeuroEval - Essential Files

## 📁 Core Files (DO NOT DELETE)

### Frontend (EDAI/frontend/)
**HTML Pages:**
- ✅ `index.html` - Dashboard to view results
- ✅ `host-session.html` - Create session & generate link
- ✅ `join-session.html` - Candidate joins via link
- ✅ `start-evaluation.html` - Main landing page
- ✅ `demo.html` - Demo session with sample data

**JavaScript:**
- ✅ `js/api.js` - API communication
- ✅ `js/dashboard.js` - Dashboard logic
- ✅ `js/host-session.js` - Host session logic
- ✅ `js/join-session.js` - Candidate join logic
- ✅ `js/charts/*.js` - All chart files

**CSS:**
- ✅ `css/styles.css` - Main styles
- ✅ `css/dark-mode-fix.css` - Dark mode styles

### Backend (EDAI/backend/)
- ✅ `__init__.py` - Flask app entry point
- ✅ `config.py` - Configuration
- ✅ `database.py` - MongoDB connection
- ✅ `routes.py` - API endpoints
- ✅ `models/` - Database schemas
- ✅ `ml/` - ML analysis modules
- ✅ `utils/` - Utility functions

### Root Files
- ✅ `check_status.py` - System status checker
- ✅ `open_app.bat` - Quick launcher
- ✅ `start_host_session.bat` - Host session launcher
- ✅ `README.md` - Main documentation
- ✅ `QUICK_ACCESS.md` - Quick links
- ✅ `SCREEN_RECORDING_FEATURE.md` - Screen recording docs
- ✅ `VIOLATION_WARNINGS_FEATURE.md` - Warnings system docs
- ✅ `.env` - Environment variables

## 🗑️ Files Removed (Unnecessary)

### Test/Debug Files:
- ❌ debug-charts.html
- ❌ debug-dashboard.html
- ❌ simple-test.html
- ❌ test-api.html
- ❌ test-charts.html
- ❌ test-host-button.html
- ❌ test-sessions.html

### Old Features:
- ❌ video-call-evaluation.html (replaced by host-session)
- ❌ evaluation.html (not using solo evaluation)
- ❌ evaluation.js
- ❌ video-call.js

### Old Documentation:
- ❌ GRAPHS_FIXED.md
- ❌ SIMPLE_VIDEO_CALL_GUIDE.md
- ❌ TROUBLESHOOTING_GRAPHS.md
- ❌ VIDEO_CALL_GUIDE.md

### Old Batch Files:
- ❌ debug_graphs.bat
- ❌ open_demo.bat
- ❌ start_video_call.bat

## 🚀 Quick Start

**Start Servers:**
1. Backend: `python EDAI/backend/__init__.py`
2. Frontend: `python -m http.server 8000` (in EDAI/frontend)

**Or use batch file:**
- Double-click: `EDAI/open_app.bat`

**Access:**
- Main: http://localhost:8000/start-evaluation.html
- Host: http://localhost:8000/host-session.html
- Dashboard: http://localhost:8000/index.html

## 📊 Current Features

1. **Host Session** - Create session, get link, share with candidate
2. **Screen Recording** - Records candidate's entire screen
3. **Fullscreen Lock** - Cannot exit during evaluation
4. **Violation Warnings** - Logs all exit attempts
5. **Real-time Monitoring** - Host sees everything
6. **Analysis Dashboard** - View results and graphs

All unnecessary files have been removed. The project is now clean and focused!
