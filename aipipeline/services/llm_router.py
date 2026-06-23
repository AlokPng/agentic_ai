from google import genai
import os
import json
import time
from dotenv import load_dotenv

load_dotenv()

# 🔥 load multiple API keys
API_KEYS = [k.strip() for k in os.getenv("GEMINI_API_KEYS", "").split(",") if k.strip()]

if not API_KEYS:
    raise Exception("No GEMINI_API_KEYS found in .env")

# 🔁 round robin index
key_index = 0


def get_next_client():
    global key_index

    key = API_KEYS[key_index]
    key_index = (key_index + 1) % len(API_KEYS)

    return genai.Client(api_key=key)


def route_with_llm(user_input):
    prompt = f"""
You are an AI system that converts user requests into structured JSON.

You MUST return:
- action (generate_data, eda, preprocess, model)
- params (object)

Rules:
1. Always return valid JSON ONLY (no text outside JSON)
2. If action = generate_data:
   - include:
     - rows (int)
     - columns (MANDATORY, cannot be empty)
3. Infer meaningful columns based on user query
4. Column types must be one of:
   int, float, string, category, datetime

Example:

Input: formula one race data

Output:
{{
  "action": "generate_data",
  "params": {{
    "rows": 50,
    "columns": {{
      "driver_name": {{"type": "string"}},
      "team": {{"type": "string"}},
      "lap_time": {{"type": "float"}},
      "position": {{"type": "int"}},
      "race_date": {{"type": "datetime"}}
    }}
  }}
}}

Input: do eda
Output:
{{
  "action": "eda",
  "params": {{}}
}}

Input: clean data
Output:
{{
  "action": "preprocess",
  "params": {{}}
}}

Input: train model
Output:
{{
  "action": "model",
  "params": {{}}
}}

User Input: {user_input}
"""

    last_error = None

    # 🔁 try all keys (round robin + retry)
    for _ in range(len(API_KEYS)):
        client = get_next_client()

        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",  # safer for quota
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json"
                    }
                )

                text = response.text.strip()

                # 🔥 safe JSON extraction
                json_start = text.find("{")
                json_end = text.rfind("}") + 1
                clean_json = text[json_start:json_end]

                parsed = json.loads(clean_json)

                # 🔥 validation
                if parsed.get("action") == "generate_data":
                    if not parsed.get("params", {}).get("columns"):
                        raise ValueError("Empty columns from LLM")

                return parsed

            except Exception as e:
                print(f"Key failed (attempt {attempt+1}):", e)
                last_error = e
                time.sleep(2)

    # 🚨 FINAL FALLBACK (VERY IMPORTANT)
    print("ALL KEYS FAILED:", last_error)

    msg = user_input.lower()

    if "eda" in msg:
        return {"action": "eda", "params": {}}

    elif "clean" in msg or "preprocess" in msg:
        return {"action": "preprocess", "params": {}}

    elif "train" in msg or "model" in msg:
        return {"action": "model", "params": {}}

    return {
        "action": "generate_data",
        "params": {
            "rows": 100,
            "columns": {
                "feature_1": {"type": "float"},
                "feature_2": {"type": "float"},
                "target": {"type": "int"}
            }
        }
    }