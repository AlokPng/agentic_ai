import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


def train_model(file_path):
    df = pd.read_csv(file_path)

    # simple assumption
    target_col = df.columns[-1]

    X = df.drop(columns=[target_col])
    y = df[target_col]

    # split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # model
    model = RandomForestClassifier()
    model.fit(X_train, y_train)

    # predictions
    y_pred = model.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)

    return {
        "target": target_col,
        "accuracy": acc,
        "report": report
    }