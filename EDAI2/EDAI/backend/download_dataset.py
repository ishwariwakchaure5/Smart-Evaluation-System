"""
Download and explore the Truth Detection/Deception Detection dataset
"""
import kagglehub
import os
import pandas as pd
import json

# Download latest version
print("Downloading dataset...")
path = kagglehub.dataset_download("thesergiu/truth-detectiondeception-detectionlie-detection")
print(f"Path to dataset files: {path}")

# List all files in the dataset
print("\n" + "="*50)
print("Files in dataset:")
print("="*50)
for root, dirs, files in os.walk(path):
    for file in files:
        file_path = os.path.join(root, file)
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
        print(f"📄 {file} ({file_size:.2f} MB)")
        print(f"   Path: {file_path}")

# Try to load and explore the data
print("\n" + "="*50)
print("Exploring dataset structure:")
print("="*50)

for root, dirs, files in os.walk(path):
    for file in files:
        file_path = os.path.join(root, file)
        
        # Check file type and try to load
        if file.endswith('.csv'):
            print(f"\n📊 Loading CSV: {file}")
            try:
                df = pd.read_csv(file_path)
                print(f"   Shape: {df.shape}")
                print(f"   Columns: {list(df.columns)}")
                print(f"\n   First few rows:")
                print(df.head())
                print(f"\n   Data types:")
                print(df.dtypes)
                print(f"\n   Summary statistics:")
                print(df.describe())
                
                # Check for label distribution
                if 'label' in df.columns:
                    print(f"\n   Label distribution:")
                    print(df['label'].value_counts())
                elif 'truth' in df.columns:
                    print(f"\n   Truth distribution:")
                    print(df['truth'].value_counts())
                elif 'deception' in df.columns:
                    print(f"\n   Deception distribution:")
                    print(df['deception'].value_counts())
                    
            except Exception as e:
                print(f"   Error loading CSV: {e}")
        
        elif file.endswith('.json'):
            print(f"\n📋 Loading JSON: {file}")
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                print(f"   Type: {type(data)}")
                if isinstance(data, dict):
                    print(f"   Keys: {list(data.keys())}")
                elif isinstance(data, list):
                    print(f"   Length: {len(data)}")
                    if len(data) > 0:
                        print(f"   First item: {data[0]}")
            except Exception as e:
                print(f"   Error loading JSON: {e}")
        
        elif file.endswith('.txt'):
            print(f"\n📝 Loading TXT: {file}")
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                print(f"   Length: {len(content)} characters")
                print(f"   First 500 characters:")
                print(content[:500])
            except Exception as e:
                print(f"   Error loading TXT: {e}")

print("\n" + "="*50)
print("Dataset exploration complete!")
print("="*50)

# Save dataset path for later use
dataset_info = {
    'path': path,
    'downloaded': True
}

with open('dataset_info.json', 'w') as f:
    json.dump(dataset_info, f, indent=2)

print(f"\nDataset path saved to: dataset_info.json")
