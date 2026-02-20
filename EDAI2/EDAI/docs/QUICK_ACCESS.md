# 🚀 NeuroEval - Quick Access Links

## ✅ Servers Running!

**Frontend Server**: ✅ Running on port 8000
**Backend API**: ✅ Running on port 5050

---

## 📱 Access Points

### 🎯 Main Start Page (Choose Your Mode)
```
http://localhost:8000/start-evaluation.html
```
**Choose from:**
- Host Session (Screen Recording + Fullscreen Lock) ⭐ RECOMMENDED
- Solo Evaluation
- Video Call (P2P)

---

### 🎬 Host Session (Create & Share Link)
```
http://localhost:8000/host-session.html
```
**For Interviewers/Proctors:**
1. Enter your name
2. Click "Create Session & Generate Link"
3. Copy link and send to candidate
4. Monitor their screen in real-time
5. See violations as they happen

---

### 📊 Dashboard (View Results)
```
http://localhost:8000/index.html
```
**View:**
- Session analysis
- Behavioral metrics
- Emotion graphs
- Gaze tracking
- Violations log

---

### 🧪 Demo Session (Test with Sample Data)
```
http://localhost:8000/demo.html
```
**Quick demo with pre-loaded data**

---

### 🔧 Debug Tools

**Test Charts:**
```
http://localhost:8000/test-charts.html
```

**Test API:**
```
http://localhost:8000/test-api.html
```

**Debug Charts:**
```
http://localhost:8000/debug-charts.html
```

---

## 🎯 Quick Workflow

### For Host (Interviewer/Proctor):

1. **Open**: http://localhost:8000/host-session.html
2. **Enter** your name and session details
3. **Click** "Create Session & Generate Link"
4. **Copy** the generated link
5. **Send** link to candidate (email, chat, etc.)
6. **Wait** for candidate to join
7. **Monitor** their screen recording in real-time
8. **Watch** for violations (ESC key, fullscreen exit attempts)
9. **End** session when complete
10. **View** analysis in dashboard

### For Candidate:

1. **Receive** link from host
2. **Click** the link
3. **Enter** your name
4. **Read** warnings about screen recording & fullscreen
5. **Click** "Join Session & Start Screen Recording"
6. **Select** screen/window to share
7. **Automatically** enters fullscreen mode
8. **Complete** evaluation (cannot exit fullscreen)
9. **End** session when done

---

## ⚠️ Important Features

### Screen Recording:
- ✅ Records candidate's entire screen
- ✅ Includes system audio
- ✅ Uploads in 5-second chunks
- ✅ Continuous monitoring

### Fullscreen Lock:
- ✅ Auto-enters fullscreen on start
- ✅ ESC key disabled
- ✅ F11 key disabled
- ✅ Cannot exit until session ends

### Violation Warnings:
- ✅ Every exit attempt logged
- ✅ Warning counter displayed
- ✅ Real-time alerts shown
- ✅ Sent to backend
- ✅ Visible to host

---

## 🔗 Backend API

**Base URL**: http://localhost:5050/api

**Endpoints:**
- POST `/system_check` - Check system status
- POST `/start_session` - Create new session
- POST `/upload_chunk` - Upload video chunk
- POST `/end_session` - End session
- POST `/run_full_analysis/<session_id>` - Trigger analysis
- GET `/get_summary/<session_id>` - Get session summary
- GET `/get_timeline/<session_id>` - Get timeline data
- GET `/sessions` - List all sessions
- POST `/live_proctoring_event` - Log violation

---

## 📝 Example Links

**Host creates session and gets:**
```
http://localhost:8000/join-session.html?code=ABC123
```

**Candidate clicks link and:**
- Enters name
- Joins session
- Screen recording starts
- Fullscreen locks
- Evaluation begins

---

## 🎉 Ready to Use!

Everything is set up and running. Just open the links above to start!

**Recommended Flow:**
1. Open host-session.html
2. Create session
3. Share link with candidate
4. Monitor in real-time
5. Review results in dashboard

---

**Need Help?**
- Check `SIMPLE_VIDEO_CALL_GUIDE.md` for detailed instructions
- Check `SCREEN_RECORDING_FEATURE.md` for screen recording details
- Check `VIOLATION_WARNINGS_FEATURE.md` for warnings system
- Run `python check_status.py` to verify system status
