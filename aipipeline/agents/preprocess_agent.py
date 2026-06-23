from services.preprocessing import preprocess_data


def run(params, user_state):
    file_path = user_state.get("dataset_path")

    if not file_path:
        return {"message": "No dataset found"}

    df, new_path, steps = preprocess_data(file_path, params)

    return {
        "message": "data preprocessing completed",
        "file": new_path,
        "preview": df.head().to_dict(orient="list"),  # 🔥 FIXED
        "steps": steps
    }