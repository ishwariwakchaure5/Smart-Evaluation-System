# NeuroEval - Viva Preparation Guide

## Project Overview
**NeuroEval** is an AI-Driven Evaluation & Proctoring System that uses multimodal behavioral analysis to assess candidates during interviews, exams, or evaluations. The system analyzes facial expressions, gaze patterns, audio features, and behavioral consistency to provide comprehensive insights.

---

## Core Technologies & Frameworks

### Backend Technologies
1. **Flask** - Python web framework for building the REST API
2. **Flask-SocketIO** - Real-time bidirectional communication for WebRTC signaling
3. **MongoDB** - NoSQL database for storing session data and analysis results
4. **PyMongo** - Python driver for MongoDB
5. **Flask-CORS** - Cross-Origin Resource Sharing for API access

### Frontend Technologies
1. **HTML5/CSS3** - Structure and styling
2. **TailwindCSS** - Utility-first CSS framework for responsive design
3. **JavaScript (ES6+)** - Client-side programming
4. **Chart.js** - Data visualization library for analytics charts
5. **WebRTC** - Real-time video/audio communication
6. **MediaRecorder API** - Browser API for recording video/audio

### Machine Learning Libraries
1. **DeepFace** - Facial emotion recognition and analysis
2. **Librosa** - Audio feature extraction and prosody analysis
3. **MediaPipe** - Face mesh detection and gaze tracking
4. **OpenCV (cv2)** - Computer vision and image processing
5. **face-api.js** - Client-side face detection (TinyFaceDetector)
6. **scikit-learn** - Machine learning algorithms (Logistic Regression, TF-IDF)
7. **TensorFlow/Keras** - Deep learning framework
8. **MoviePy** - Video processing and chunk merging

---

## Key Concepts & Terms

### 1. Behavioral Analysis

#### **Emotion Detection**
- **Definition**: Identifying facial expressions and mapping them to emotions
- **Emotions Detected**: Happy, Sad, Angry, Surprise, Fear, Disgust, Neutral
- **Technology**: DeepFace library with pre-trained models
- **Use Case**: Understanding candidate's emotional state during evaluation

#### **Gaze Tracking**
- **Definition**: Monitoring eye movement and direction
- **Metrics**: Gaze direction (left, right, center, up, down), stability score
- **Technology**: MediaPipe Face Mesh (468 facial landmarks)
- **Use Case**: Detecting attention, focus, and potential cheating behavior

#### **Audio Prosody Analysis**
- **Definition**: Analyzing voice characteristics and speech patterns
- **Features Extracted**:
  - **Pitch (F0)**: Fundamental frequency of voice
  - **Energy**: Volume/loudness of speech
  - **Speaking Rate**: Words per minute
  - **MFCC**: Mel-Frequency Cepstral Coefficients (voice fingerprint)
- **Technology**: Librosa library
- **Use Case**: Detecting stress, confidence, and vocal patterns

### 2. Advanced Behavioral Metrics

#### **Dishonesty/Anomaly Index**
- **Definition**: Composite score indicating behavioral anomalies
- **Components** (8 metrics):
  1. **Gaze Aversion**: Looking away from camera
  2. **Micro-Expression Frequency**: Rapid facial changes
  3. **Speech Hesitation**: Pauses and stuttering
  4. **Emotional Inconsistency**: Mismatched emotions
  5. **Cognitive Load Spikes**: Sudden mental effort increases
  6. **Facial Touch Frequency**: Self-soothing gestures
  7. **Blink Rate Anomaly**: Unusual blinking patterns
  8. **Voice Pitch Variation**: Unstable vocal pitch
- **Score Range**: 0.0 (no anomalies) to 1.0 (high anomalies)
- **Use Case**: Identifying potential deception or stress

#### **Behavioral Consistency Score**
- **Definition**: Measures stability of behavior across time segments
- **Method**: Temporal segmentation analysis
- **Metrics Analyzed**:
  - Emotion distribution consistency
  - Gaze pattern stability
  - Audio feature variance
- **Score Range**: 0.0 (inconsistent) to 1.0 (highly consistent)
- **Use Case**: Detecting behavioral changes or rehearsed responses

#### **Micro-Expression Burst Detection**
- **Definition**: Identifying rapid, involuntary facial expressions
- **Burst Types**:
  1. **Surprise Burst**: Rapid eyebrow raise
  2. **Fear Burst**: Quick fear expression
  3. **Disgust Burst**: Brief disgust reaction
  4. **Contempt Burst**: Asymmetric lip movement
  5. **Stress Burst**: Tension indicators
- **Detection Window**: 5 frames (~200ms)
- **Threshold**: 3+ micro-expressions = burst
- **Use Case**: Detecting genuine vs. masked emotions

#### **Emotional Dissonance**
- **Definition**: Mismatch between visual emotions and audio emotions
- **Calculation**: Distance between facial emotion and vocal emotion
- **Score Range**: 0.0 (aligned) to 1.0 (mismatched)
- **Use Case**: Detecting fake emotions or stress

#### **Cognitive Load**
- **Definition**: Mental effort required during task
- **Indicators**:
  - Increased blink rate
  - Pupil dilation
  - Facial tension
  - Speech hesitation
- **Score Range**: 0.0 (low) to 1.0 (high)
- **Use Case**: Understanding task difficulty and mental state

### 3. Text-Based Deception Detection

#### **PolitiFact Dataset**
- **Source**: Kaggle dataset with 11,188 political statements
- **Labels**: True, Mostly True, Half True, Mostly False, False, Pants on Fire
- **Use Case**: Training text deception classifier

#### **TF-IDF (Term Frequency-Inverse Document Frequency)**
- **Definition**: Statistical measure of word importance
- **Purpose**: Converting text to numerical features
- **Use Case**: Feature extraction for text classification

#### **Logistic Regression**
- **Definition**: Binary classification algorithm
- **Model Accuracy**: ~64% on PolitiFact dataset
- **Use Case**: Predicting truthfulness of text statements

### 4. Proctoring Features

#### **Face Detection**
- **Technology**: face-api.js with TinyFaceDetector
- **Real-time**: Updates every 100ms
- **Visual Feedback**: Green bounding boxes around faces
- **Use Case**: Ensuring candidate presence and identity

#### **Lip-Sync Analysis**
- **Definition**: Checking if audio matches video (anti-deepfake)
- **Method**: DTW (Dynamic Time Warping) between audio and visual features
- **Score Range**: 0.0 (no sync) to 1.0 (perfect sync)
- **Use Case**: Detecting video manipulation or deepfakes

#### **Integrity Flags**
- **Types**:
  - Multiple faces detected
  - No face detected
  - Looking away for extended period
  - Audio-visual mismatch
  - Suspicious behavior patterns
- **Severity Levels**: Low, Medium, High, Critical
- **Use Case**: Automated proctoring alerts

### 5. System Architecture

#### **Session Management**
- **Session ID**: UUID for each evaluation session
- **Candidate ID**: Unique identifier for test-taker
- **Status**: Active, Completed, Analyzed
- **Metadata**: Name, timestamp, duration

#### **Video Chunk Processing**
- **Chunk Size**: 5-second segments
- **Format**: WebM with VP8 video codec and Opus audio codec
- **Upload**: Real-time streaming to backend
- **Merging**: Concatenation using MoviePy after session ends

#### **Database Schema (MongoDB)**
Collections:
1. **sessions** - Session metadata
2. **frame_emotions** - Per-frame emotion data
3. **gaze_frames** - Gaze tracking data
4. **audio_windows** - Audio analysis results
5. **lip_sync_scores** - Synchronization scores
6. **fusion_results** - Combined behavioral metrics

#### **API Endpoints**
- `POST /api/start_session` - Create new session
- `POST /api/upload_chunk` - Upload video chunk
- `POST /api/end_session` - Finalize session
- `POST /api/run_full_analysis/<session_id>` - Run ML analysis
- `GET /api/get_summary/<session_id>` - Get analysis summary
- `GET /api/get_timeline/<session_id>` - Get timeline data
- `GET /api/check_video_ready/<session_id>` - Check merge status
- `POST /api/analyze_text` - Analyze text for deception
- `POST /api/analyze_transcript` - Analyze interview transcript

### 6. WebRTC Video Call

#### **WebRTC (Web Real-Time Communication)**
- **Definition**: Browser API for peer-to-peer video/audio
- **Components**:
  - **RTCPeerConnection**: Manages peer connection
  - **ICE Candidates**: Network path discovery
  - **SDP (Session Description Protocol)**: Media capabilities exchange
- **Signaling**: Socket.IO for offer/answer exchange
- **Use Case**: Live interviewer-candidate video calls

#### **Socket.IO Events**
- `join-room` - Join video call room
- `offer` - Send WebRTC offer
- `answer` - Send WebRTC answer
- `ice-candidate` - Exchange ICE candidates
- `leave-room` - Exit video call

### 7. Data Visualization

#### **Chart Types**
1. **Cognitive Load Curve** - Line chart showing mental effort over time
2. **Emotional Dissonance Timeline** - Area chart of emotion mismatch
3. **Gaze Direction Chart** - Multi-line chart of eye movement
4. **Emotion Timeline** - Stacked area chart of emotions
5. **Audio-Visual Comparison** - Dual-axis chart
6. **Lip-Sync Deviation** - Line chart with threshold markers
7. **Audio Prosody** - Multi-line chart (pitch, energy, rate)

#### **Chart.js Configuration**
- **Responsive**: Auto-resize with viewport
- **Dark Mode**: Theme-aware colors
- **Tooltips**: Interactive data points
- **Legends**: Color-coded labels
- **Animations**: Smooth transitions

---

## Machine Learning Pipeline

### 1. Data Collection Phase
```
User starts session → Camera/Mic access → Real-time recording → 
5-second chunks → Upload to backend → Store in uploads folder
```

### 2. Processing Phase
```
Session ends → Merge video chunks → Extract audio → 
Frame extraction (every 2nd frame) → Feature extraction
```

### 3. Analysis Phase
```
Emotion Detection (DeepFace) → Gaze Tracking (MediaPipe) → 
Audio Analysis (Librosa) → Behavioral Fusion → 
Anomaly Detection → Consistency Analysis → Store results in MongoDB
```

### 4. Visualization Phase
```
Frontend requests data → API returns JSON → 
Chart.js renders visualizations → Dashboard displays insights
```

---

## Key Algorithms & Methods

### 1. Face Detection
- **Algorithm**: TinyFaceDetector (lightweight CNN)
- **Input Size**: 224x224 pixels
- **Score Threshold**: 0.5 (50% confidence)
- **Output**: Bounding box coordinates (x, y, width, height)

### 2. Emotion Recognition
- **Model**: DeepFace with FER2013 dataset
- **Architecture**: Convolutional Neural Network (CNN)
- **Input**: 48x48 grayscale face image
- **Output**: 7 emotion probabilities

### 3. Gaze Estimation
- **Method**: Face mesh landmark analysis
- **Landmarks Used**: Eye corners, pupils, nose tip
- **Calculation**: Vector from nose to eye center
- **Output**: Direction (left/right/center/up/down) + stability score

### 4. Audio Feature Extraction
```python
# Pitch extraction
f0 = librosa.yin(audio, fmin=50, fmax=400)

# Energy calculation
energy = librosa.feature.rms(y=audio)

# MFCC extraction
mfcc = librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=13)
```

### 5. DTW (Dynamic Time Warping)
- **Purpose**: Measure similarity between two time series
- **Use Case**: Lip-sync analysis (audio vs. visual features)
- **Window Size**: 10 seconds
- **Output**: Distance score (lower = better sync)

### 6. Text Classification
```python
# TF-IDF Vectorization
vectorizer = TfidfVectorizer(max_features=5000)
X = vectorizer.fit_transform(texts)

# Logistic Regression
model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)
```

---

## Performance Metrics

### Model Accuracy
- **Emotion Detection**: ~70-75% (DeepFace on FER2013)
- **Text Deception**: ~64% (Logistic Regression on PolitiFact)
- **Face Detection**: ~95% (TinyFaceDetector)

### System Performance
- **Frame Processing**: 2 FPS (every 2nd frame)
- **Face Detection**: 10 FPS (100ms intervals)
- **Chunk Upload**: Real-time (5-second intervals)
- **Video Merge Time**: 2-5 seconds per minute of recording
- **Full Analysis Time**: 30-60 seconds per session

---

## Security & Privacy

### Data Protection
- **Local Storage**: Videos stored on local server
- **Session Isolation**: UUID-based session IDs
- **No Cloud Upload**: All processing done locally
- **CORS Protection**: API access control

### Ethical Considerations
- **Consent**: User must allow camera/microphone access
- **Transparency**: Clear indication of recording status
- **Data Retention**: Sessions can be deleted
- **Bias Mitigation**: Multiple metrics to avoid single-point bias

---

## Common Viva Questions & Answers

### Q1: Why did you choose Flask over Django?
**A**: Flask is lightweight and flexible, perfect for building REST APIs. It has minimal boilerplate and allows us to add only the components we need (SocketIO for WebRTC, CORS for API access). Django would be overkill for our use case.

### Q2: How does face detection work in real-time?
**A**: We use face-api.js with TinyFaceDetector, a lightweight CNN model that runs in the browser. It processes video frames every 100ms, detects faces, and draws green bounding boxes using HTML5 Canvas overlay.

### Q3: What is the difference between emotion and sentiment?
**A**: Emotion is facial expression (visual), while sentiment is the feeling conveyed through voice/text (audio/linguistic). We analyze both and compare them to detect emotional dissonance.

### Q4: How do you prevent cheating?
**A**: Multiple methods:
- Face detection (ensures presence)
- Gaze tracking (detects looking away)
- Multiple face detection (detects others in frame)
- Behavioral anomaly detection (flags suspicious patterns)
- Integrity flags with severity levels

### Q5: What is the accuracy of your emotion detection?
**A**: DeepFace achieves ~70-75% accuracy on the FER2013 dataset. However, we use multiple metrics (not just emotion) to make final assessments, reducing reliance on any single model.

### Q6: How does WebRTC work?
**A**: WebRTC enables peer-to-peer video/audio communication:
1. Peers exchange capabilities (SDP)
2. Find network paths (ICE candidates)
3. Establish direct connection (RTCPeerConnection)
4. Stream media (getUserMedia API)
5. Signaling server (Socket.IO) coordinates the handshake

### Q7: Why MongoDB instead of SQL?
**A**: MongoDB is schema-flexible, perfect for storing varied analysis results (emotions, gaze, audio features). It handles JSON-like documents naturally, making it easy to store complex nested data structures.

### Q8: How do you handle video chunk merging?
**A**: 
1. Record in 5-second WebM chunks
2. Upload chunks in real-time
3. After session ends, use MoviePy to concatenate chunks
4. Extract audio separately using VideoFileClip
5. Store merged video path in database

### Q9: What is cognitive load and how do you measure it?
**A**: Cognitive load is mental effort. We measure it using:
- Blink rate (increases with load)
- Facial tension (frowning, jaw clenching)
- Speech hesitation (pauses, filler words)
- Gaze instability (erratic eye movement)

### Q10: Can your system detect deepfakes?
**A**: Partially. Our lip-sync analysis uses DTW to check if audio matches video. If there's significant mismatch, it flags potential manipulation. However, advanced deepfakes may still bypass this.

---

## Project Limitations

1. **Lighting Dependency**: Face detection requires good lighting
2. **Camera Quality**: Low-resolution cameras reduce accuracy
3. **Cultural Bias**: Emotion models trained primarily on Western faces
4. **Internet Dependency**: WebRTC requires stable connection
5. **Processing Time**: Full analysis takes 30-60 seconds
6. **ML Model Accuracy**: Not 100% accurate, should be used as assistance tool
7. **Privacy Concerns**: Recording and analyzing faces raises ethical questions

---

## Future Enhancements

1. **Multi-language Support**: Analyze non-English speech
2. **Advanced Deepfake Detection**: Use GAN-based detection
3. **Real-time Analysis**: Process during recording, not after
4. **Mobile App**: Native iOS/Android applications
5. **Cloud Deployment**: AWS/Azure hosting for scalability
6. **Advanced NLP**: Use transformers (BERT) for text analysis
7. **Attention Heatmaps**: Visualize where candidate looks
8. **Voice Stress Analysis**: VSA for lie detection
9. **Behavioral Biometrics**: Typing patterns, mouse movements
10. **Integration APIs**: Connect with LMS platforms (Moodle, Canvas)

---

## Technical Jargon Glossary

- **API**: Application Programming Interface
- **REST**: Representational State Transfer
- **WebRTC**: Web Real-Time Communication
- **SDP**: Session Description Protocol
- **ICE**: Interactive Connectivity Establishment
- **STUN/TURN**: NAT traversal protocols
- **CNN**: Convolutional Neural Network
- **RNN**: Recurrent Neural Network
- **MFCC**: Mel-Frequency Cepstral Coefficients
- **DTW**: Dynamic Time Warping
- **TF-IDF**: Term Frequency-Inverse Document Frequency
- **UUID**: Universally Unique Identifier
- **CORS**: Cross-Origin Resource Sharing
- **WebM**: Web Media file format
- **VP8**: Video codec
- **Opus**: Audio codec
- **MongoDB**: NoSQL document database
- **Socket.IO**: Real-time communication library
- **Chart.js**: JavaScript charting library
- **TailwindCSS**: Utility-first CSS framework

---

## Conclusion

NeuroEval demonstrates the integration of multiple AI/ML technologies to create a comprehensive behavioral analysis system. It combines computer vision, audio processing, natural language processing, and real-time communication to provide insights into candidate behavior during evaluations.

**Key Takeaways**:
- Multimodal analysis is more reliable than single-source
- Real-time processing requires optimization
- Ethical considerations are paramount
- System should assist, not replace, human judgment

---

**Good luck with your viva! 🎓**
