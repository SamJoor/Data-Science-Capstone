from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")
RAW_DATASET = DATA_DIR / "master_dataset.csv"
CLEAN_DATASET = DATA_DIR / "model_dataset.csv"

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

REQUIRED_COLUMNS = ["sample_name", "label"] + FEATURE_COLUMNS

def main():
    if not RAW_DATASET.exists():
        raise FileNotFoundError(f"Missing dataset: {RAW_DATASET}")

    df = pd.read_csv(RAW_DATASET)

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df[REQUIRED_COLUMNS].copy()

    df["sample_name"] = df["sample_name"].astype(str)
    df["label"] = df["label"].astype(str).str.lower().str.strip()

    df = df[df["label"].isin(["benign", "malware"])].copy()

    for col in FEATURE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=FEATURE_COLUMNS + ["label"])
    df = df.drop_duplicates(subset=["sample_name"], keep="last")
    df = df.sort_values(["label", "sample_name"]).reset_index(drop=True)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_DATASET, index=False)

    print("Saved cleaned dataset to:", CLEAN_DATASET)
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("\nClass counts:")
    print(df["label"].value_counts())

if __name__ == "__main__":
    main()