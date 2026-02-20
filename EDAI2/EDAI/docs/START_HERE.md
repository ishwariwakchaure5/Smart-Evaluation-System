# 🚀 NeuroEval - Project Running!

## ✅ Servers Status

**Frontend Server**: ✅ Running on port 8000
**Backend API**: ✅ Running on port 5050

---

## 🎯 Quick Access Links

### 🏠 Main Landing Page
```
http://localhost:8000/start-evaluation.html
```
**Choose your mode and get started**

---

### 🎬 Host Session (CREATE SESSION HERE)
```
http://localhost:8000/host-session.html
```

**Steps:**
1. Enter your name
2. Click "Create Session & Generate Link"
3. Copy the link
4. Send to candidate
5. Monitor their screen in real-time

---

### 📊 Dashboard (VIEW RESULTS)
```
http://localhost:8000/index.html
```
**View analysis, graphs, and violations**

---

### 🧪 Demo Session (TEST WITH SAMPLE DATA)
```
http://localhost:8000/demo.html
```
**Quick demo to see how it works**

---

## 🎯 How It Works

### For Host (You):
1. Open: http://localhost:8000/host-session.html
2. Enter your name
3. Click "Create Session & Generate Link"
4. **Copy the generated link**
5. Send link to candidate (email, chat, etc.)
6. Wait for candidate to join
7. Monitor their screen recording
8. See violations in real-time
9. End session when done
10. View analysis in dashboard

### For Candidate:
1. Click the link you sent them
2. Enter their name
3. Click "Join Session & Start Screen Recording"
4. Browser asks to share screen → They select screen
5. **Automatically enters fullscreen (locked)**
6. Their screen is recorded
7. Cannot exit fullscreen
8. Complete evaluation
9. End session

---

## ⚠️ Key Features

✅ **Screen Recording** - Records entire screen (not just camera)
✅ **Fullscreen Lock** - Cannot exit during session
✅ **Violation Warnings** - Every exit attempt logged
✅ **Real-time Monitoring** - Host sees everything
✅ **Auto-upload** - 5-second chunks to backend
✅ **Analysis Dashboard** - Graphs and metrics

---

## 🔧 System Status

Run this to check status:
```bash
python EDAI/check_status.py
```

---

## 📝 Example Flow

```
1. You open host-session.html
2. Enter "John Smith - Interviewer"
3. Click "Create Session"
4. Get link: http://localhost:8000/join-session.html?code=ABC123
5. Send to candidate
6. Candidate clicks link
7. Candidate enters name
8. Candidate clicks "Join & Start Recording"
9. Screen recording starts
10. Fullscreen locks
11. You monitor in real-time
12. Candidate completes evaluation
13. You click "End Session & Analyze"
14. View results in dashboard
```

---

## 🎉 Ready to Use!

**Everything is running and ready!**

Just open: http://localhost:8000/host-session.html

---

## 💡 Tips

- **Test first**: Use demo.html to see sample data
- **Browser**: Use Chrome or Firefox for best results
- **Permissions**: Candidate must allow screen sharing
- **Fullscreen**: Candidate cannot exit once started
- **Violations**: All exit attempts are logged

---

**Need Help?**
- Check `QUICK_ACCESS.md` for all links
- Check `SCREEN_RECORDING_FEATURE.md` for details
- Check `VIOLATION_WARNINGS_FEATURE.md` for warnings info
