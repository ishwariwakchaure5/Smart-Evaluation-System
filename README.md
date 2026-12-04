# Smart Evaluation System (NeuroEval)

An AI proctoring system for online assessments and interviews. Instead of only recording the webcam, it looks at several signals from a candidate's session together (face, eyes, voice and written answers) and flags moments that look suspicious, so a human reviewer knows where to look.

## Problem

Remote hiring and online exams are easy to game. Most proctoring tools record the screen or webcam but don't understand what they see. They miss signs like a candidate repeatedly looking away, a second person in the frame, or a sudden change in stress level.

## What it analyses

| Signal | How | Code |
|---|---|---|
| Facial emotion | DeepFace, 7 basic emotions per frame | `backend/ml/emotion_detector.py` |
| Voice | Librosa features (MFCCs, pitch, energy, speaking rate) | `backend/ml/audio_analyzer.py` |
| Gaze and attention | MediaPipe Face Mesh landmarks, gaze direction and stability | `backend/ml/gaze_tracker.py` |
| Micro-expressions | short bursts of expression change | `backend/ml/micro_expression_detector.py` |
| Lip sync | whether lip movement matches the audio | `backend/ml/lip_sync_analyzer.py` |
| Written answers | TF-IDF + scikit-learn classifier for deceptive answers | `backend/ml/text_deception_detector.py`, `models/text_deception_model.pkl` |
| Behaviour over time | consistency and anomaly checks across the session | `backend/ml/behavioral_consistency.py`, `backend/ml/anomaly_detector.py` |

A fusion step (`backend/ml/fusion_engine.py`) combines these into one view of the session.

## How a session works

1. The examiner creates a session on the **host page** and sends the link to the candidate.
2. The candidate joins, passes a system check, and takes an MCQ test or a video-call evaluation.
3. Video is uploaded in chunks while the session runs. Live proctoring events are logged.
4. When the session ends, the backend runs the full analysis.
5. The **dashboard** shows a summary, a timeline of flagged moments, and a downloadable report.

## Tech stack

- **Backend:** Python, Flask (REST API in `backend/routes.py`), MongoDB
- **ML:** DeepFace, MediaPipe, Librosa, OpenCV, scikit-learn
- **Frontend:** HTML, CSS, JavaScript (`frontend/`)

## Project structure

```
EDAI2/EDAI/
├── backend/
│   ├── routes.py      # API: sessions, chunk upload, analysis, reports
│   ├── database.py    # MongoDB access
│   ├── ml/            # one file per signal + fusion engine
│   └── utils/         # video processing
├── frontend/          # host, candidate, test and dashboard pages
└── docs/              # setup and feature notes
```

Setup notes are in [EDAI2/EDAI/docs](EDAI2/EDAI/docs).

## Note

The system flags moments for a human to review. It does not decide on its own that a candidate cheated.
