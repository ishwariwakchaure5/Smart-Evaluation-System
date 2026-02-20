# Quick Start - Demo Sessions

## 🚀 Quick Commands

### Create Demos
```bash
cd EDAI2/EDAI
python backend\create_pass_fail_demos.py
```

### View Dashboard
Open: http://localhost:8000/index.html

### Test API
Open: http://localhost:8000/test-demo-api.html

## 📊 What You'll See

### PASS Demo (John_Doe_PASS)
- ✓ Green badge: 100% score
- ✓ All graphs show GOOD metrics
- ✓ Only 1 minor flag

### FAIL Demo (Jane_Smith_FAIL)
- ✗ Red badge: 0% score
- ✗ All graphs show BAD metrics
- ✗ 8 flags (2 critical)

## 🔍 Verification

1. Select "John_Doe_PASS" from dropdown
2. Verify all 8 charts render
3. Check green PASS badge appears
4. Select "Jane_Smith_FAIL" from dropdown
5. Verify graphs show different data
6. Check red FAIL badge appears

## 📁 Key Files

- **Create**: `backend/create_pass_fail_demos.py`
- **Dashboard**: `frontend/index.html`
- **Test**: `frontend/test-demo-api.html`
- **Docs**: `docs/DEMO_SESSIONS_COMPLETE.md`

## ⚠️ Troubleshooting

**Graphs not showing?**
1. Open browser console (F12)
2. Check for errors
3. Test API: http://localhost:8000/test-demo-api.html

**Sessions not in dropdown?**
1. Recreate demos (run script again)
2. Refresh browser
3. Check MongoDB is running

## ✅ Success Indicators

- Dropdown shows 2 sessions
- Both sessions load without errors
- All 8 charts render for each session
- PASS shows green badge
- FAIL shows red badge with reasons
- Different graph data for PASS vs FAIL
