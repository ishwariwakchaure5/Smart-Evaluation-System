"""
Text-Based Deception Detection
Analyzes text (transcripts, responses) for deceptive language patterns
Trained on PolitiFact dataset
"""
import numpy as np
import pandas as pd
import pickle
import os
import logging
from typing import Dict, List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import re
from collections import Counter

logger = logging.getLogger(__name__)

class TextDeceptionDetector:
    def __init__(self, model_path='models/text_deception_model.pkl'):
        """
        Initialize text deception detector
        Args:
            model_path: Path to save/load trained model
        """
        self.model_path = model_path
        self.vectorizer = None
        self.classifier = None
        self.is_trained = False
        self.linguistic_patterns = self._initialize_linguistic_patterns()
        
        # Try to load existing model
        if os.path.exists(model_path):
            self.load_model()
        
        logger.info("TextDeceptionDetector initialized")
    
    def _initialize_linguistic_patterns(self) -> Dict:
        """Initialize linguistic patterns associated with deception"""
        return {
            'hedging': [
                'maybe', 'perhaps', 'possibly', 'might', 'could', 'probably',
                'i think', 'i believe', 'i guess', 'sort of', 'kind of'
            ],
            'distancing': [
                'that person', 'that man', 'that woman', 'someone', 'they',
                'those people', 'certain individuals'
            ],
            'negative_emotions': [
                'hate', 'angry', 'upset', 'frustrated', 'annoyed', 'irritated',
                'furious', 'mad', 'disgusted'
            ],
            'certainty': [
                'absolutely', 'definitely', 'certainly', 'clearly', 'obviously',
                'undoubtedly', 'without doubt', 'for sure', 'no question'
            ],
            'generalizations': [
                'always', 'never', 'everyone', 'nobody', 'all', 'none',
                'every time', 'no one'
            ],
            'evasive': [
                'as far as i know', 'to the best of my knowledge', 'i dont recall',
                'i cant remember', 'if i remember correctly', 'i may have'
            ]
        }
    
    def train(self, dataset_path: str, test_size=0.2, random_state=42) -> Dict:
        """
        Train the text deception detector on PolitiFact dataset
        Args:
            dataset_path: Path to politifact_clean_binarized.csv
            test_size: Proportion of test set
            random_state: Random seed
        Returns:
            Training results and metrics
        """
        try:
            logger.info(f"Loading dataset from {dataset_path}")
            df = pd.read_csv(dataset_path)
            
            # Prepare data
            X = df['statement'].values
            y = df['veracity'].values
            
            logger.info(f"Dataset loaded: {len(X)} samples")
            logger.info(f"Class distribution: {Counter(y)}")
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=random_state, stratify=y
            )
            
            logger.info(f"Training set: {len(X_train)}, Test set: {len(X_test)}")
            
            # Create TF-IDF vectorizer
            logger.info("Creating TF-IDF vectorizer...")
            self.vectorizer = TfidfVectorizer(
                max_features=5000,
                ngram_range=(1, 3),
                min_df=2,
                max_df=0.95,
                stop_words='english'
            )
            
            # Transform text to features
            X_train_vec = self.vectorizer.fit_transform(X_train)
            X_test_vec = self.vectorizer.transform(X_test)
            
            logger.info(f"Feature matrix shape: {X_train_vec.shape}")
            
            # Train classifier
            logger.info("Training classifier...")
            self.classifier = LogisticRegression(
                max_iter=1000,
                random_state=random_state,
                class_weight='balanced'
            )
            
            self.classifier.fit(X_train_vec, y_train)
            
            # Evaluate
            y_pred = self.classifier.predict(X_test_vec)
            accuracy = accuracy_score(y_test, y_pred)
            
            logger.info(f"Training complete! Accuracy: {accuracy:.4f}")
            
            # Get detailed metrics
            report = classification_report(y_test, y_pred, output_dict=True)
            conf_matrix = confusion_matrix(y_test, y_pred)
            
            self.is_trained = True
            
            # Save model
            self.save_model()
            
            return {
                'accuracy': float(accuracy),
                'classification_report': report,
                'confusion_matrix': conf_matrix.tolist(),
                'train_size': len(X_train),
                'test_size': len(X_test),
                'feature_count': X_train_vec.shape[1]
            }
        
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            raise
    
    def predict(self, text: str) -> Dict:
        """
        Predict if text is deceptive
        Args:
            text: Text to analyze
        Returns:
            Prediction results with confidence and analysis
        """
        if not self.is_trained:
            return {
                'error': 'Model not trained',
                'deception_probability': 0.5,
                'is_deceptive': False
            }
        
        try:
            # Vectorize text
            text_vec = self.vectorizer.transform([text])
            
            # Predict
            prediction = self.classifier.predict(text_vec)[0]
            probabilities = self.classifier.predict_proba(text_vec)[0]
            
            # Get linguistic features
            linguistic_features = self._analyze_linguistic_features(text)
            
            # Get top influential words
            top_words = self._get_top_influential_words(text, prediction)
            
            return {
                'is_deceptive': bool(prediction == 0),
                'is_truthful': bool(prediction == 1),
                'deception_probability': float(probabilities[0]),
                'truthfulness_probability': float(probabilities[1]),
                'confidence': float(max(probabilities)),
                'prediction_label': 'Deceptive' if prediction == 0 else 'Truthful',
                'linguistic_features': linguistic_features,
                'top_influential_words': top_words,
                'text_length': len(text),
                'word_count': len(text.split())
            }
        
        except Exception as e:
            logger.error(f"Error predicting: {str(e)}")
            return {
                'error': str(e),
                'deception_probability': 0.5,
                'is_deceptive': False
            }
    
    def analyze_transcript(self, transcript: str, segment_size=100) -> Dict:
        """
        Analyze a full transcript by segments
        Args:
            transcript: Full interview transcript
            segment_size: Words per segment
        Returns:
            Comprehensive analysis of transcript
        """
        if not self.is_trained:
            return {'error': 'Model not trained'}
        
        try:
            # Split into sentences
            sentences = self._split_into_sentences(transcript)
            
            # Analyze each sentence
            sentence_analyses = []
            deceptive_count = 0
            
            for i, sentence in enumerate(sentences):
                if len(sentence.split()) < 3:  # Skip very short sentences
                    continue
                
                analysis = self.predict(sentence)
                analysis['sentence_index'] = i
                analysis['sentence'] = sentence
                sentence_analyses.append(analysis)
                
                if analysis['is_deceptive']:
                    deceptive_count += 1
            
            # Overall statistics
            total_sentences = len(sentence_analyses)
            deception_rate = deceptive_count / total_sentences if total_sentences > 0 else 0
            
            # Identify high-risk segments
            high_risk_segments = [
                s for s in sentence_analyses 
                if s['deception_probability'] > 0.7
            ]
            
            # Aggregate linguistic features
            all_linguistic = self._aggregate_linguistic_features(sentence_analyses)
            
            return {
                'total_sentences': total_sentences,
                'deceptive_sentences': deceptive_count,
                'truthful_sentences': total_sentences - deceptive_count,
                'deception_rate': float(deception_rate),
                'overall_assessment': self._assess_transcript(deception_rate),
                'sentence_analyses': sentence_analyses,
                'high_risk_segments': high_risk_segments,
                'linguistic_summary': all_linguistic,
                'word_count': len(transcript.split()),
                'character_count': len(transcript)
            }
        
        except Exception as e:
            logger.error(f"Error analyzing transcript: {str(e)}")
            return {'error': str(e)}
    
    def _analyze_linguistic_features(self, text: str) -> Dict:
        """Analyze linguistic patterns in text"""
        text_lower = text.lower()
        
        features = {}
        for pattern_type, patterns in self.linguistic_patterns.items():
            count = sum(1 for pattern in patterns if pattern in text_lower)
            features[pattern_type] = count
        
        # Additional features
        features['exclamation_marks'] = text.count('!')
        features['question_marks'] = text.count('?')
        features['first_person_pronouns'] = len(re.findall(r'\b(i|me|my|mine|myself)\b', text_lower))
        features['third_person_pronouns'] = len(re.findall(r'\b(he|she|they|them|their)\b', text_lower))
        features['negations'] = len(re.findall(r'\b(not|no|never|nothing|nobody|nowhere)\b', text_lower))
        
        return features
    
    def _get_top_influential_words(self, text: str, prediction: int, top_n=5) -> List[Dict]:
        """Get words that most influenced the prediction"""
        try:
            text_vec = self.vectorizer.transform([text])
            feature_names = self.vectorizer.get_feature_names_out()
            
            # Get coefficients
            coefficients = self.classifier.coef_[0]
            
            # Get non-zero features in text
            non_zero_indices = text_vec.nonzero()[1]
            
            # Calculate influence
            influences = []
            for idx in non_zero_indices:
                word = feature_names[idx]
                coef = coefficients[idx]
                influence = text_vec[0, idx] * coef
                influences.append({
                    'word': word,
                    'influence': float(influence),
                    'direction': 'deceptive' if coef < 0 else 'truthful'
                })
            
            # Sort by absolute influence
            influences.sort(key=lambda x: abs(x['influence']), reverse=True)
            
            return influences[:top_n]
        
        except Exception as e:
            logger.error(f"Error getting influential words: {str(e)}")
            return []
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _aggregate_linguistic_features(self, sentence_analyses: List[Dict]) -> Dict:
        """Aggregate linguistic features across all sentences"""
        aggregated = {}
        
        if not sentence_analyses:
            return aggregated
        
        # Sum all linguistic features
        for analysis in sentence_analyses:
            features = analysis.get('linguistic_features', {})
            for key, value in features.items():
                aggregated[key] = aggregated.get(key, 0) + value
        
        # Calculate averages
        total = len(sentence_analyses)
        for key in aggregated:
            aggregated[f'{key}_avg'] = aggregated[key] / total
        
        return aggregated
    
    def _assess_transcript(self, deception_rate: float) -> str:
        """Assess overall transcript based on deception rate"""
        if deception_rate < 0.2:
            return 'Highly Truthful - Very low deception indicators'
        elif deception_rate < 0.4:
            return 'Mostly Truthful - Some minor deception indicators'
        elif deception_rate < 0.6:
            return 'Mixed - Moderate deception indicators present'
        elif deception_rate < 0.8:
            return 'Mostly Deceptive - Significant deception indicators'
        else:
            return 'Highly Deceptive - Strong deception indicators throughout'
    
    def save_model(self):
        """Save trained model to disk"""
        try:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            
            model_data = {
                'vectorizer': self.vectorizer,
                'classifier': self.classifier,
                'is_trained': self.is_trained
            }
            
            with open(self.model_path, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info(f"Model saved to {self.model_path}")
        
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
    
    def load_model(self):
        """Load trained model from disk"""
        try:
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.vectorizer = model_data['vectorizer']
            self.classifier = model_data['classifier']
            self.is_trained = model_data['is_trained']
            
            logger.info(f"Model loaded from {self.model_path}")
        
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            self.is_trained = False
