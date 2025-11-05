import os
import sys
import json
import pandas as pd
import asyncio

# Ensure backend package is importable
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from app.services.drift_detector import drift_detector  # type: ignore


async def main():
    root = os.path.abspath(os.path.join(CURRENT_DIR, '..', '..'))
    ref_path = os.path.join(root, 'Air_Quality.csv')
    curr_path = os.path.join(root, 'Air_Quality1.csv')

    if not os.path.exists(ref_path) or not os.path.exists(curr_path):
        print(json.dumps({
            "error": "CSV files not found",
            "reference_exists": os.path.exists(ref_path),
            "current_exists": os.path.exists(curr_path),
            "reference_path": ref_path,
            "current_path": curr_path,
        }))
        return

    reference_data = pd.read_csv(ref_path)
    current_data = pd.read_csv(curr_path)

    result = await drift_detector.detect_drift(
        model_name='AirQualityModel',
        reference_data=reference_data,
        current_data=current_data
    )
    print(json.dumps(result))


if __name__ == '__main__':
    asyncio.run(main())


