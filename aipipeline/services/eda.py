import pandas as pd
import matplotlib
matplotlib.use('Agg')  # 🔥 FIX: disable GUI

import matplotlib.pyplot as plt
import os


def run_eda(file_path):
    df = pd.read_csv(file_path)

    # basic summary
    summary = df.describe(include="all").to_dict()

    #  create simple plot (first numeric column)
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns

    plot_path = None

    if len(numeric_cols) > 0:
        col = numeric_cols[0]

        os.makedirs("media/plots", exist_ok=True)

        plot_path = f"media/plots/{col}_plot.png"

        plt.figure()
        df[col].hist()
        plt.title(f"Distribution of {col}")
        plt.savefig(plot_path)
        plt.close()

    return {
        "message": "EDA completed",
        "summary": summary,
        "plot_url": plot_path
    }