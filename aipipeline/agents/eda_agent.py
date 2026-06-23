import numpy as np
from services.eda import run_eda


def clean_nan(obj):
    if isinstance(obj, dict):
        return {k: clean_nan(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_nan(v) for v in obj]
    elif isinstance(obj, float):
        if np.isnan(obj) or np.isinf(obj):
            return None
    return obj


def run(params, user_state):
    file_path = user_state.get("dataset_path")

    if not file_path:
        return {"message": "No dataset found"}

    result = run_eda(file_path)

    # CRITICAL FIX → remove NaN
    result = clean_nan(result)

    return result