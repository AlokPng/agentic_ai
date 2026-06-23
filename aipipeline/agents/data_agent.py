


from services.synthetic_data import generate_realistic_data

def run(params):
    n = params.get("rows", 10)
    columns = params.get("columns", {})

    df, path = generate_realistic_data(columns, n)

    return {
        "message": f"dataset generated with {n} rows",
        "file": path,
        "preview": df.head().to_dict(orient="list")
    }