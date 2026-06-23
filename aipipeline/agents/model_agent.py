from services.modeling import train_model


def run(params, user_state):
    file_path = user_state.get("dataset_path")

    if not file_path:
        return {"message": "no dataset found, generate data first"}

    result = train_model(file_path)

    return {
        "message": "model trained successfully",
        "target": result["target"],
        "accuracy": result["accuracy"],
        "report": result["report"]
    }