"""
Train the text deception detection model on PolitiFact dataset
"""
import json
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import directly to avoid __init__.py issues
import importlib.util
spec = importlib.util.spec_from_file_location("text_deception_detector", 
                                               os.path.join(os.path.dirname(__file__), "ml", "text_deception_detector.py"))
text_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(text_module)
TextDeceptionDetector = text_module.TextDeceptionDetector

def main():
    print("="*60)
    print("Text Deception Detection Model Training")
    print("="*60)
    
    # Load dataset path
    try:
        with open('dataset_info.json', 'r') as f:
            dataset_info = json.load(f)
        dataset_path = dataset_info['path']
    except:
        print("Error: dataset_info.json not found!")
        print("Please run download_dataset.py first")
        return
    
    # Path to binarized dataset
    dataset_file = os.path.join(dataset_path, 'politifact_clean_binarized.csv')
    
    if not os.path.exists(dataset_file):
        print(f"Error: Dataset file not found at {dataset_file}")
        return
    
    print(f"\nDataset: {dataset_file}")
    print("\nInitializing text deception detector...")
    
    # Initialize detector
    detector = TextDeceptionDetector(model_path='models/text_deception_model.pkl')
    
    print("\nStarting training...")
    print("This may take a few minutes...\n")
    
    # Train model
    results = detector.train(dataset_file, test_size=0.2, random_state=42)
    
    # Display results
    print("\n" + "="*60)
    print("Training Complete!")
    print("="*60)
    
    print(f"\nAccuracy: {results['accuracy']:.4f} ({results['accuracy']*100:.2f}%)")
    print(f"Training samples: {results['train_size']}")
    print(f"Test samples: {results['test_size']}")
    print(f"Features extracted: {results['feature_count']}")
    
    print("\n" + "-"*60)
    print("Classification Report:")
    print("-"*60)
    
    report = results['classification_report']
    print(f"\nClass 0 (Deceptive):")
    print(f"  Precision: {report['0']['precision']:.4f}")
    print(f"  Recall: {report['0']['recall']:.4f}")
    print(f"  F1-Score: {report['0']['f1-score']:.4f}")
    
    print(f"\nClass 1 (Truthful):")
    print(f"  Precision: {report['1']['precision']:.4f}")
    print(f"  Recall: {report['1']['recall']:.4f}")
    print(f"  F1-Score: {report['1']['f1-score']:.4f}")
    
    print("\n" + "-"*60)
    print("Confusion Matrix:")
    print("-"*60)
    conf_matrix = results['confusion_matrix']
    print(f"\n                Predicted")
    print(f"              Decep  Truth")
    print(f"Actual Decep  {conf_matrix[0][0]:5d}  {conf_matrix[0][1]:5d}")
    print(f"       Truth  {conf_matrix[1][0]:5d}  {conf_matrix[1][1]:5d}")
    
    print("\n" + "="*60)
    print("Model saved successfully!")
    print("="*60)
    
    # Test with example
    print("\n" + "="*60)
    print("Testing with example statements:")
    print("="*60)
    
    examples = [
        "I absolutely did not take the money from the office.",
        "To the best of my knowledge, I may have seen something.",
        "The economy is doing great and unemployment is at record lows.",
        "I think maybe possibly it could have happened that way."
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"\nExample {i}: \"{example}\"")
        result = detector.predict(example)
        print(f"  Prediction: {result['prediction_label']}")
        print(f"  Confidence: {result['confidence']:.2%}")
        print(f"  Deception Probability: {result['deception_probability']:.2%}")
    
    print("\n" + "="*60)
    print("Training complete! Model ready to use.")
    print("="*60)

if __name__ == '__main__':
    main()
