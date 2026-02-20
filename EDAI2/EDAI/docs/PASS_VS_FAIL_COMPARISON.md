# PASS vs FAIL Demo Comparison

## Visual Differences in Charts

### 1. Cognitive Load Curve
**PASS Demo:**
- Cognitive load: 40-60% (moderate, stable)
- Smooth curve with minor variations
- Indicates comfortable task difficulty

**FAIL Demo:**
- Cognitive load: 70-90% (very high, erratic)
- Sharp spikes and irregular patterns
- Indicates extreme mental strain or confusion

---

### 2. Emotional Dissonance Timeline
**PASS Demo:**
- Dissonance: 20-30% (low, consistent)
- Minimal gap between facial and vocal emotions
- Shows authentic emotional expression

**FAIL Demo:**
- Dissonance: 60-80% (high, variable)
- Large gap between face and voice emotions
- Suggests fake or masked emotions

---

### 3. Emotion Analysis
**PASS Demo:**
- Dominant emotions: Happy (65%), Neutral (70%), Surprise (50%)
- Positive emotional profile
- Natural emotional transitions

**FAIL Demo:**
- Dominant emotions: Angry (55%), Fear (50%), Sad (45%), Disgust (40%)
- Negative emotional profile
- Erratic emotional changes

---

### 4. Gaze Analysis
**PASS Demo:**
- Gaze direction: Mostly center (80% of time)
- Occasional brief looks left/right
- Stability: 85% (very stable)

**FAIL Demo:**
- Gaze direction: Scattered (left, right, up, down)
- Rarely looking at camera
- Stability: 35% (very unstable)
- Suggests looking at external resources

---

### 5. Audio/Prosody Analysis
**PASS Demo:**
- Pitch: 180-230 Hz (stable, natural range)
- Energy: 65-75% (consistent volume)
- Speaking rate: 140-160 WPM (normal pace)
- Emotion: Neutral (calm)

**FAIL Demo:**
- Pitch: 220-395 Hz (erratic, wide range)
- Energy: 35-80% (inconsistent volume)
- Speaking rate: 95-215 WPM (variable pace)
- Emotion: Angry/Fear (stressed)

---

### 6. Lip-Sync Deviation
**PASS Demo:**
- Sync score: 88-94% (excellent)
- Deviation: 6-12% (minimal)
- Audio matches video perfectly

**FAIL Demo:**
- Sync score: 45-77% (poor)
- Deviation: 23-55% (significant)
- Suggests potential deepfake or audio manipulation

---

### 7. Integrity Flags
**PASS Demo:**
- Total flags: 1
- Severity: Low
- Type: Brief gaze aversion (45 seconds)
- Description: "Brief look away from camera"

**FAIL Demo:**
- Total flags: 8
- Critical flags: 2
- Types:
  1. Multiple faces (15s) - CRITICAL
  2. No face detected (45s) - HIGH
  3. Gaze aversion (67s) - HIGH
  4. Audio-visual mismatch (89s) - CRITICAL
  5. Suspicious behavior (112s) - HIGH
  6. Emotional inconsistency (134s) - MEDIUM
  7. Extended off-screen (156s) - MEDIUM
  8. Cognitive overload (178s) - MEDIUM

---

## Metrics Comparison Table

| Metric | PASS Demo | FAIL Demo | Threshold | Status |
|--------|-----------|-----------|-----------|--------|
| **Authenticity Score** | 85% | 55% | ≥ 70% | ✓ PASS / ✗ FAIL |
| **Cheating Suspicion** | 15% | 68% | ≤ 30% | ✓ PASS / ✗ FAIL |
| **Behavioral Consistency** | 78% | 48% | ≥ 65% | ✓ PASS / ✗ FAIL |
| **Dishonesty Index** | 22% | 72% | ≤ 35% | ✓ PASS / ✗ FAIL |
| **Total Flags** | 1 | 8 | ≤ 3 | ✓ PASS / ✗ FAIL |
| **Critical Flags** | 0 | 2 | = 0 | ✓ PASS / ✗ FAIL |
| **Overall Score** | 100% | 0% | ≥ 70% | ✓ PASS / ✗ FAIL |

---

## Behavioral Patterns

### PASS Demo (John Doe)
```
✓ Maintains eye contact with camera
✓ Stable emotional state (mostly happy/neutral)
✓ Consistent voice pitch and energy
✓ Natural speaking pace
✓ Low stress indicators
✓ Authentic facial expressions match voice
✓ Minimal cognitive strain
✓ No suspicious behavior detected
```

### FAIL Demo (Jane Smith)
```
✗ Frequently looks away from camera
✗ Negative emotional state (angry/fear/sad)
✗ Erratic voice pitch and energy
✗ Variable speaking pace (too fast/slow)
✗ High stress indicators
✗ Facial expressions don't match voice
✗ Extreme cognitive strain
✗ Multiple suspicious behaviors detected
```

---

## How to View Differences

1. **Open Dashboard**: http://localhost:8000/index.html
2. **Select PASS Demo**: Choose "demo_candidate_PASS" from dropdown
3. **Observe Charts**: Note the smooth, stable patterns
4. **Check Status**: See green ✓ PASS badge
5. **Switch to FAIL Demo**: Choose "demo_candidate_FAIL"
6. **Compare Charts**: Note the erratic, unstable patterns
7. **Check Status**: See red ✗ FAIL badge with reasons

---

## Key Visual Indicators

### Green Flags (PASS)
- 🟢 Smooth, stable chart lines
- 🟢 Values within normal ranges
- 🟢 Consistent patterns over time
- 🟢 Minimal flags/violations
- 🟢 Positive emotions dominant
- 🟢 High gaze stability

### Red Flags (FAIL)
- 🔴 Erratic, spiky chart lines
- 🔴 Values in extreme ranges
- 🔴 Inconsistent patterns
- 🔴 Multiple flags/violations
- 🔴 Negative emotions dominant
- 🔴 Low gaze stability

---

## Technical Implementation

### Data Generation
- **PASS**: Low variance, centered around optimal values
- **FAIL**: High variance, extreme values, multiple anomalies

### Chart Rendering
- Same Chart.js configuration for both
- Data differences create visual distinctions
- Color coding helps identify issues

### Threshold Evaluation
- Automated comparison against predefined thresholds
- Binary pass/fail decision
- Detailed failure reasons provided

---

## Use Cases

### For Demonstrations
- Show stakeholders the difference between good and bad candidates
- Illustrate how the system detects anomalies
- Explain threshold-based evaluation

### For Training
- Train evaluators on what to look for
- Understand behavioral patterns
- Learn to interpret charts

### For Validation
- Verify system is working correctly
- Test threshold adjustments
- Validate ML model outputs

---

## Conclusion

The PASS and FAIL demos clearly demonstrate how behavioral analysis can distinguish between authentic and suspicious behavior. The visual differences in charts make it easy to identify issues at a glance, while detailed metrics provide quantitative evidence for decisions.
