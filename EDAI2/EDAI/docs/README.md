# NeuroEval - Hybrid AI-Driven Evaluation & Proctoring System

NeuroEval is a production-ready hybrid (edge + server) AI system for multimodal evaluation and proctoring. It combines real-time client-side monitoring with advanced server-side ML analysis to detect behavioral patterns, emotional states, cognitive load, and integrity violations.

## 🎯 Features

### Client-Side (Edge)
- **Face Presence Detection**: Real-time multi-face detection
- **Lightweight Gaze Tracking**: Continuous gaze direction monitoring
- **Continuous Recording**: Video/audio chunk recording (3-5 seconds)
- **Environment Anomaly Detection**: Real-time proctoring flags
- **Camera/Mic Permission Handling**: Secure media access

### Server-Side (Flask Backend)
- **Emotion Detection**: DeepFace/FER-based facial emotion analysis
- **Audio Emotion & Prosody**: Librosa-based audio feature extraction
- **Gaze Refinement**: Mediapipe FaceMesh for precise gaze tracking
- **Behavioral Data Fusion**: Multi-modal behavioral analysis
- **Emotional Dissonance Scoring**: Face-audio emotion alignment
- **Cognitive Load Estimation**: Stress and anxiety curve analysis
- **Voice-Face Synchronization**: DTW-based lip-sync integrity check
- **Integrity & Cheating Risk Scoring**: Comprehensive risk assessment
- **HR Dashboard Report Generation**: Detailed evaluation summaries

## 📁 Project Structure

```
EDAI/
├── backend/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration settings
│   ├── database.py              # MongoDB connection
│   ├── routes.py                # API endpoints
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py           # MongoDB schemas
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── emotion_detector.py  # DeepFace/FER emotion detection
│   │   ├── audio_analyzer.py    # Librosa audio analysis
│   │   ├── gaze_tracker.py      # Mediapipe gaze tracking
│   │   ├── fusion_engine.py     # Behavioral fusion
│   │   └── lip_sync_analyzer.py # DTW lip-sync analysis
│   └── utils/
│       ├── __init__.py
│       └── video_processor.py   # Video processing utilities
├── frontend/
│   ├── index.html               # Dashboard UI
│   ├── evaluation.html          # Evaluation interface
│   ├── css/
│   │   └── styles.css           # Custom styles
│   └── js/
│       ├── api.js               # API service module
│       ├── dashboard.js         # Dashboard controller
│       ├── evaluation.js        # Evaluation interface logic
│       └── charts/
│           ├── dissonanceChart.js
│           ├── gazeChart.js
│           ├── emotionTimelineChart.js
│           ├── audioVisualChart.js
│           ├── cognitiveLoadChart.js
│           └── lipSyncChart.js
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
└── README.md                    # This file
```

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js (for frontend development, optional)
- MongoDB (local or remote)
- FFmpeg (for video processing)
- Webcam and microphone

### 1. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Setup MongoDB

```bash
# Install MongoDB (if not already installed)
# macOS: brew install mongodb-community
# Ubuntu: sudo apt-get install mongodb
# Windows: Download from mongodb.com

# Start MongoDB service
mongod  # or: brew services start mongodb-community
```

### 3. Configure Environment Variables

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your settings
# MONGODB_URI=mongodb://localhost:27017/
# MONGODB_DB=neuroeval
# SECRET_KEY=your-secret-key-here
```

### 4. Create Upload Directory

```bash
mkdir -p uploads
```

### 5. Run Backend Server

```bash
# From project root
cd backend
python __init__.py

# Or using Flask CLI
export FLASK_APP=__init__.py
flask run --host=0.0.0.0 --port=5000
```

The backend will be available at `http://localhost:5000`

### 6. Setup Frontend

The frontend is static HTML/CSS/JS. You can:

**Option A: Simple HTTP Server**
```bash
cd frontend
python -m http.server 8000
```

**Option B: Use a Web Server**
- Serve the `frontend/` directory using nginx, Apache, or any static file server
- Ensure CORS is enabled for API calls

Access the dashboard at `http://localhost:8000/index.html`

## 📡 API Endpoints

### Session & Streaming

#### `POST /api/system_check`
Check system readiness
```json
Response: {
  "status": "success",
  "database": "connected",
  "models_ready": true
}
```

#### `POST /api/start_session`
Start a new evaluation session
```json
Request: {
  "candidate_id": "candidate_123",
  "metadata": {}
}
Response: {
  "status": "success",
  "session_id": "uuid",
  "candidate_id": "candidate_123"
}
```

#### `POST /api/upload_chunk`
Upload video/audio chunk
```json
Form Data:
  - session_id: string
  - chunk_number: int
  - timestamp: float
  - video: file (webm/mp4)
  - audio: file (wav/mp3)
```

#### `POST /api/end_session`
End evaluation session
```json
Request: {
  "session_id": "uuid"
}
Response: {
  "status": "success",
  "duration": 120.5
}
```

### Analysis & Dashboard

#### `POST /api/run_full_analysis/<session_id>`
Trigger full ML analysis pipeline
```json
Response: {
  "status": "success",
  "message": "Analysis started"
}
```

#### `GET /api/get_summary/<session_id>`
Get HR summary report
```json
Response: {
  "status": "success",
  "summary": {
    "authenticity_score": 0.85,
    "cheating_suspicion_score": 0.15,
    "behavioral_risk_index": 0.25,
    "timeline": {...},
    "metrics": {...}
  }
}
```

#### `GET /api/get_timeline/<session_id>`
Get detailed timeline data
```json
Response: {
  "status": "success",
  "timeline": {
    "fusion_results": [...],
    "integrity_flags": [...]
  }
}
```

## 🧠 ML Modules Explained

### 1. Facial Emotion Detection (`emotion_detector.py`)

Uses **DeepFace** or **FER** to detect emotions from video frames:
- Extracts emotion probability vectors (happy, sad, angry, neutral, fear, surprise)
- Detects multiple faces
- Returns dominant emotion and confidence scores

**Output**: `frame_emotions` collection with emotion vectors per frame

### 2. Audio Emotion & Prosody (`audio_analyzer.py`)

Uses **Librosa** for audio feature extraction:
- **MFCC**: Mel-frequency cepstral coefficients (13-20 features)
- **ZCR**: Zero Crossing Rate (speech activity)
- **RMS**: Root Mean Square energy
- **Spectral Features**: Centroid, rolloff, pitch
- Predicts audio emotion vector

**Output**: `audio_windows` collection with prosody features and emotion predictions

### 3. Gaze Tracking (`gaze_tracker.py`)

Uses **Mediapipe FaceMesh** for gaze refinement:
- Head pose estimation (pitch, yaw, roll)
- Gaze classification: center/left/right/up/down/offscreen
- Lip landmark extraction for lip-sync

**Output**: `gaze_frames` collection with gaze patterns

### 4. Behavioral Data Fusion (`fusion_engine.py`)

Fuses multimodal data to compute:
- **Emotional Dissonance**: Euclidean distance between face/audio emotions
- **Cognitive Load**: Composite of stress, gaze instability, dissonance
- **Stress & Anxiety Curves**: Time-series stress indicators
- **Gaze Stability**: Percentage of center gaze
- **Behavioral Risk**: Composite risk score

**Output**: `fusion_results` collection with fused metrics

### 5. Voice-Face Synchronization (`lip_sync_analyzer.py`)

Uses **DTW (Dynamic Time Warping)** for lip-sync integrity:
- Extracts lip movement features from video
- Extracts phoneme timings from audio
- Aligns using DTW algorithm
- Computes sync deviation and authenticity score
- Estimates playback/deepfake probability

**Output**: `lip_sync_scores` collection with integrity metrics

## 📊 Data Flow

```
1. Client (evaluation.html)
   ├── Requests camera/mic permissions
   ├── Records 5-second chunks
   └── Uploads to /api/upload_chunk

2. Backend (routes.py)
   ├── Receives chunks
   ├── Lightweight edge processing (face count, flags)
   └── Stores chunks

3. End Session
   ├── Merges video chunks (FFmpeg)
   ├── Extracts audio
   └── Updates session status

4. Full Analysis (run_full_analysis)
   ├── Extracts frames from video
   ├── Processes each frame:
   │   ├── Emotion detection (DeepFace)
   │   └── Gaze tracking (Mediapipe)
   ├── Processes audio windows:
   │   ├── Prosody extraction (Librosa)
   │   └── Phoneme timing
   ├── Lip-sync analysis (DTW)
   ├── Behavioral fusion
   └── Generates HR insights

5. Dashboard (index.html)
   ├── Fetches summary & timeline
   ├── Visualizes metrics
   └── Displays integrity flags
```

## 🗄️ MongoDB Collections

### `candidates`
Stores candidate information
```json
{
  "candidate_id": "string",
  "name": "string",
  "email": "string",
  "created_at": "datetime"
}
```

### `sessions`
Session metadata
```json
{
  "session_id": "uuid",
  "candidate_id": "string",
  "started_at": "datetime",
  "ended_at": "datetime",
  "status": "active|completed|aborted",
  "video_path": "string",
  "audio_path": "string"
}
```

### `frame_emotions`
Per-frame emotion detection
```json
{
  "session_id": "uuid",
  "frame_number": "int",
  "timestamp": "float",
  "emotion_vector": {"happy": 0.8, "sad": 0.1, ...},
  "dominant_emotion": "happy",
  "face_count": 1
}
```

### `gaze_frames`
Gaze tracking data
```json
{
  "session_id": "uuid",
  "timestamp": "float",
  "gaze_class": "center|left|right|up|down|offscreen",
  "head_pose": {"pitch": 0.1, "yaw": -0.2, "roll": 0.05}
}
```

### `audio_windows`
Audio analysis windows
```json
{
  "session_id": "uuid",
  "timestamp": "float",
  "emotion_vector": {...},
  "prosody_features": {
    "mfcc": [0.1, 0.2, ...],
    "zcr": 0.05,
    "rms": 0.3,
    "pitch": 200
  }
}
```

### `lip_sync_scores`
Lip-sync integrity metrics
```json
{
  "session_id": "uuid",
  "sync_deviation": 0.15,
  "authenticity_score": 0.85,
  "playback_probability": 0.1,
  "sync_quality": "good"
}
```

### `fusion_results`
Fused behavioral metrics
```json
{
  "session_id": "uuid",
  "timestamp": "float",
  "emotional_dissonance": 0.25,
  "cognitive_load": 0.45,
  "stress_level": 0.3,
  "gaze_stability": 0.8,
  "behavioral_risk": 0.2
}
```

### `integrity_flags`
Proctoring events
```json
{
  "session_id": "uuid",
  "timestamp": "float",
  "flag_type": "multiple_faces|face_absent|gaze_off|...",
  "severity": "low|medium|high|critical",
  "description": "string"
}
```

### `hr_insights`
Final HR summary
```json
{
  "session_id": "uuid",
  "summary": {
    "authenticity_score": 0.85,
    "cheating_suspicion_score": 0.15,
    "behavioral_risk_index": 0.25
  },
  "timeline": {...},
  "metrics": {...}
}
```

## 🎨 Dashboard Features

### Overview Section
- Candidate snapshot
- Metrics summary (authenticity, cheating risk, lip-sync)
- Proctoring flags summary
- Behavioral insights (auto-generated)

### Behavior Metrics
- Cognitive load curve
- Emotional dissonance timeline

### Emotion Analysis
- Audio-visual emotion timeline
- Emotion comparison charts

### Gaze Analysis
- Gaze direction over time
- Gaze pattern heatmap

### Audio/Prosody Analysis
- Audio features timeline

### Integrity Flags
- Lip-sync deviation curve
- Proctoring events table

### Downloads
- PDF report generation
- CSV data export

## 🔧 Configuration

Edit `backend/config.py` or `.env` file:

```python
# Processing settings
FRAME_SAMPLE_RATE = 2  # Process every Nth frame
AUDIO_WINDOW_SIZE = 3  # seconds
FUSION_WINDOW_SIZE = 5  # seconds
DTW_WINDOW_SIZE = 10  # seconds for lip-sync
```

## 🐛 Troubleshooting

### Backend Issues

**MongoDB Connection Error**
```bash
# Check if MongoDB is running
mongosh  # or: mongo

# Verify connection string in .env
```

**ML Model Loading Errors**
```bash
# DeepFace downloads models on first use
# Ensure internet connection for first run
# Models are cached in ~/.deepface/weights/
```

**FFmpeg Not Found**
```bash
# Install FFmpeg
# macOS: brew install ffmpeg
# Ubuntu: sudo apt-get install ffmpeg
```

### Frontend Issues

**CORS Errors**
- Ensure backend CORS is enabled (already configured)
- Check API_BASE_URL in `frontend/js/api.js`

**Camera/Mic Permissions**
- Browser may block access
- Use HTTPS in production (required for getUserMedia)

**Charts Not Rendering**
- Check browser console for errors
- Ensure Chart.js is loaded
- Verify data format matches chart expectations

## 📝 Development Notes

### Adding New ML Models

1. Create new module in `backend/ml/`
2. Implement detection/analysis logic
3. Add to `routes.py` processing pipeline
4. Update schemas if needed

### Extending Dashboard

1. Add new chart component in `frontend/js/charts/`
2. Update `dashboard.js` to initialize/update chart
3. Add section in `index.html`
4. Update API if new data needed

## 🔒 Security Considerations

- **API Keys**: Never commit `.env` file
- **HTTPS**: Required for production (getUserMedia)
- **Input Validation**: Validate all user inputs
- **File Upload Limits**: Configured in `config.py`
- **Database Access**: Use authentication in production

## 📄 License

This project is provided as-is for evaluation purposes.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## 📧 Support

For issues or questions, please open an issue on the repository.

---

**NeuroEval** - Advanced AI-Driven Evaluation & Proctoring System


