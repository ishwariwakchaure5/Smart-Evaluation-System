# MCQ Test Feature - Quick Start Guide

## 🚀 How to Use

### Step 1: Start Test
1. Open: http://localhost:8000/start-evaluation.html
2. Click "Solo Evaluation"
3. Enter your name
4. Click "Start Recording Session"

### Step 2: Select Topic
1. Choose from 4 topics:
   - Computer Networks
   - Java Programming
   - Python Programming
   - Cybersecurity

2. Select difficulty:
   - Easy (more easy questions)
   - Medium (balanced)
   - Hard (more hard questions)

3. Click "Start Test"

### Step 3: Take Test
- Answer 30 multiple-choice questions
- Your video is recorded on the right side
- 45 minutes to complete
- Navigate freely between questions
- Click "Submit Test" when done

### Step 4: View Results
- See your score and performance label
- View charts analyzing your performance
- Check question-by-question breakdown
- Print or take another test

## 📊 What You Get

### Instant Analysis
- Overall score percentage
- Correct/incorrect breakdown
- Time taken
- Performance by difficulty level
- Answer distribution chart
- Complete question review

### Performance Labels
- 90-100%: Excellent!
- 75-89%: Very Good!
- 60-74%: Good
- 40-59%: Fair
- 0-39%: Needs Improvement

## 🎯 Features

✅ Live video monitoring  
✅ 30 questions per test  
✅ 3 difficulty levels  
✅ 45-minute timer  
✅ Question navigator  
✅ Progress tracking  
✅ Comprehensive analysis  
✅ Interactive charts  
✅ Print results  

## 📁 Files

- `frontend/topic-selection.html` - Choose topic
- `frontend/mcq-test.html` - Take test
- `frontend/test-results.html` - View results
- `docs/MCQ_TEST_FEATURE.md` - Full documentation

## 🔧 Customization

### Add Questions
Edit `frontend/js/mcq-questions.js`

### Change Timer
Edit `frontend/js/mcq-test.js` line with `startTimer(45 * 60)`

### Add Topics
1. Add card in `topic-selection.html`
2. Add questions in `mcq-questions.js`

## ✅ Ready to Test!

Open: http://localhost:8000/start-evaluation.html
