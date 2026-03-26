from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import joblib

DATA_DIR = Path("data")
OUTPUT_DIR = Path("outputs")
MODEL_DIR = OUTPUT_DIR / "models"

DATASET = DATA_DIR / "model_dataset.csv"
RF_MODEL_FILE = MODEL_DIR / "random_forest.joblib"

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

FEATURE_LABELS = {
    "total_process_creation_events": "Total process creation events",
    "unique_process_names": "Unique process names",
    "max_process_tree_depth": "Maximum process tree depth",
    "total_file_write_events": "Total file write events",
    "unique_directories_modified": "Unique directories modified",
    "ratio_system_directory_writes": "Ratio of system directory writes",
    "total_registry_modification_events": "Total registry modification events",
    "persistence_key_modifications": "Persistence-related registry modifications",
    "total_outbound_connections": "Total outbound connections",
    "unique_destination_ips": "Unique destination IPs",
    "unique_ports_contacted": "Unique ports contacted",
    "max_command_line_length": "Maximum command-line length",
    "total_dns_queries": "Total DNS queries",
}

CLASS_LABELS = {
    "benign": "Benign",
    "malware": "Suspicious / malware-like",
}


def pretty_feature_name(feature: str) -> str:
    return FEATURE_LABELS.get(feature, feature.replace("_", " ").title())


def main():
    if not DATASET.exists():
        raise FileNotFoundError(f"Missing dataset: {DATASET}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATASET)

    # Map class names for cleaner figure text
    display_df = df.copy()
    display_df["label_display"] = display_df["label"].map(CLASS_LABELS).fillna(display_df["label"])

    # 1. Class distribution
    class_counts = (
        display_df["label_display"]
        .value_counts()
        .reindex(["Benign", "Suspicious / malware-like"])
        .dropna()
    )

    fig, ax = plt.subplots(figsize=(7, 5))
    class_counts.plot(kind="bar", ax=ax)
    ax.set_title("Class Distribution of the Final Dataset")
    ax.set_xlabel("Execution class")
    ax.set_ylabel("Number of runs")
    ax.tick_params(axis="x", rotation=0)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "class_distribution.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 2. Correlation heatmap
    corr = df[FEATURE_COLUMNS].corr()
    readable_feature_names = [pretty_feature_name(col) for col in FEATURE_COLUMNS]

    fig, ax = plt.subplots(figsize=(12, 10))
    im = ax.imshow(corr, interpolation="nearest", aspect="auto")
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Correlation coefficient")

    ax.set_xticks(range(len(FEATURE_COLUMNS)))
    ax.set_yticks(range(len(FEATURE_COLUMNS)))
    ax.set_xticklabels(readable_feature_names, rotation=90)
    ax.set_yticklabels(readable_feature_names)
    ax.set_title("Correlation Heatmap of Engineered Behavioral Features")

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "correlation_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 3. Feature histograms
    for feature in FEATURE_COLUMNS:
        readable_name = pretty_feature_name(feature)

        benign = display_df[display_df["label"] == "benign"][feature]
        suspicious = display_df[display_df["label"] == "malware"][feature]

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(benign, bins=15, alpha=0.7, label="Benign")
        ax.hist(suspicious, bins=15, alpha=0.7, label="Suspicious / malware-like")
        ax.set_title(f"Distribution of {readable_name}")
        ax.set_xlabel(readable_name)
        ax.set_ylabel("Frequency")
        ax.legend()
        fig.tight_layout()
        fig.savefig(OUTPUT_DIR / f"hist_{feature}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)

    # 4. Random forest feature importance
    if RF_MODEL_FILE.exists():
        rf_model = joblib.load(RF_MODEL_FILE)
        importances = rf_model.feature_importances_

        importance_df = pd.DataFrame({
            "feature": FEATURE_COLUMNS,
            "feature_display": [pretty_feature_name(col) for col in FEATURE_COLUMNS],
            "importance": importances,
        }).sort_values("importance", ascending=True)

        importance_df.to_csv(OUTPUT_DIR / "random_forest_feature_importance.csv", index=False)

        fig, ax = plt.subplots(figsize=(10, 7))
        ax.barh(importance_df["feature_display"], importance_df["importance"])
        ax.set_title("Random Forest Feature Importance")
        ax.set_xlabel("Importance")
        ax.set_ylabel("Behavioral feature")
        fig.tight_layout()
        fig.savefig(OUTPUT_DIR / "random_forest_feature_importance.png", dpi=300, bbox_inches="tight")
        plt.close(fig)

    print("Saved figures to:", OUTPUT_DIR)


if __name__ == "__main__":
    main()