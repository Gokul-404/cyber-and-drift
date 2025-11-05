import asyncio
import pandas as pd
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.drift_detector import drift_detector

async def test_drift_detection():
    print("Testing drift detection service...")
    
    # Read the test data
    ref_data = pd.read_csv('../../reference_data.csv')
    curr_data = pd.read_csv('../../current_data.csv')
    
    print(f"Reference data shape: {ref_data.shape}")
    print(f"Current data shape: {curr_data.shape}")
    print(f"Reference data columns: {list(ref_data.columns)}")
    print(f"Current data columns: {list(curr_data.columns)}")
    
    # Test drift detection
    result = await drift_detector.detect_drift(
        model_name="TestModel",
        reference_data=ref_data,
        current_data=curr_data
    )
    
    print("\nDrift Detection Result:")
    print("-" * 40)
    for key, value in result.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    asyncio.run(test_drift_detection())