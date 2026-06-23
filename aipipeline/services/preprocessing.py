import pandas as pd
import os
from datetime import datetime
from sklearn.preprocessing import MinMaxScaler
from sklearn.preprocessing import MinMaxScaler, StandardScaler

def preprocess_data(file_path, params):
    print("RUNNING NEW PREPROCESS LOGIC")
    print("PARAMS:", params)
    steps = []

    df = pd.read_csv(file_path)

    # remove id
    df = df[[col for col in df.columns if "id" not in col.lower()]]
    steps.append("Removed ID columns")

    # missing values
    for col in df.columns:
        if df[col].dtype in ["int64", "float64"]:
            df[col] = df[col].fillna(df[col].mean())
        else:
            df[col] = df[col].fillna(df[col].mode()[0])
    steps.append("Handled missing values")

    # encoding

    if params.get("operation") == "encode":
        for col in df.select_dtypes(include=["object"]).columns:
            df[col] = df[col].astype("category").cat.codes
        steps.append("Encoded categorical columns")

    # scaling
    operation = params.get("operation")
    column = params.get("column")

    if operation in ["normalize", "normalise", "scale"] and column:
        if column in df.columns:
            scaler = MinMaxScaler()
            df[column] = scaler.fit_transform(df[[column]])

            #  FIX: round values (important for UI + JSON)
            df[column] = df[column].round(3)

            steps.append(f"Normalized {column}")

    elif operation == "standardize" and column:
        if column in df.columns:
            scaler = StandardScaler()
            df[column] = scaler.fit_transform(df[[column]])

            #  round for readability
            df[column] = df[column].round(3)

        steps.append(f"Standardized {column}")

    # save
    new_path = f"media/datasets/preprocessed_{datetime.now().timestamp()}.csv"
    df.to_csv(new_path, index=False)

    return df, new_path, steps