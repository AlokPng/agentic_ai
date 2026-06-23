from services.llm_router import get_next_client
import pandas as pd
import os
from datetime import datetime
import json
import time


def generate_realistic_data(columns, n):
    schema = {col: details["type"] for col, details in columns.items()}

    prompt = f"""
Generate a realistic dataset with {n} rows.

Schema:
{schema}

Rules:
- return ONLY JSON array
- no explanation
- values must be realistic
- follow column types strictly
"""

    last_error = None

    # 🔁 try all keys (same pattern as router)
    for _ in range(3):
        client = get_next_client()

        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )

            text = response.text.strip()

            start = text.find("[")
            end = text.rfind("]") + 1
            clean = text[start:end]

            data = json.loads(clean)

            df = pd.DataFrame(data)

            # save file
            os.makedirs("media/datasets", exist_ok=True)
            file_path = f"media/datasets/dataset_{datetime.now().timestamp()}.csv"
            df.to_csv(file_path, index=False)

            return df, file_path

        except Exception as e:
            print("LLM DATA GEN ERROR:", e)
            last_error = e
            time.sleep(2)

    # 🚨 fallback (very important)
    print("ALL KEYS FAILED IN DATA GEN:", last_error)

    # simple fallback dataset
    df = pd.DataFrame([{k: f"{k}_1" for k in schema.keys()}])

    os.makedirs("media/datasets", exist_ok=True)
    file_path = f"media/datasets/fallback_{datetime.now().timestamp()}.csv"
    df.to_csv(file_path, index=False)

    return df, file_path