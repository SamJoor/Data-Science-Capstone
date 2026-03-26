from pathlib import Path
import argparse
import joblib
import pandas as pd

MODEL_FILE = Path("outputs/models/random_forest.joblib")

FEATURE_COLUMNS = [
    "total_process_creation_events",
    "unique_process_names",
    "max_process_tree_depth",
    "total_file_write_events",
    "unique_directories_modified",
    "ratio_system_directory_writes",
    "total_registry_modification_events",
    "persistence_key_modifications",
    "total_outbound_connections",
    "unique_destination_ips",
    "unique_ports_contacted",
    "max_command_line_length",
    "total_dns_queries",
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Path to one-row feature CSV")
    args = parser.parse_args()

    if not MODEL_FILE.exists():
        raise FileNotFoundError(f"Missing model: {MODEL_FILE}")

    row_path = Path(args.csv)
    if not row_path.exists():
        raise FileNotFoundError(f"Missing feature row CSV: {row_path}")

    model = joblib.load(MODEL_FILE)
    df = pd.read_csv(row_path)

    X = df[FEATURE_COLUMNS]
    pred = model.predict(X)[0]
    prob = model.predict_proba(X)[0, 1]

    pred_label = "malware" if pred == 1 else "benign"

    print("Prediction:", pred_label)
    print("Malware probability:", round(float(prob), 4))

if __name__ == "__main__":
    main()