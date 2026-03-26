from pathlib import Path
import json
import matplotlib.pyplot as plt
import pandas as pd

from sklearn.metrics import (
    confusion_matrix,
    ConfusionMatrixDisplay,
    roc_curve,
    auc,
)

DATA_DIR = Path("data")
OUTPUT_DIR = Path("outputs")
METRICS_FILE = OUTPUT_DIR / "metrics.json"
PREDICTIONS_FILE = OUTPUT_DIR / "test_predictions.csv"

REPORT_FILE = OUTPUT_DIR / "evaluation_report.txt"
LR_CM_FILE = OUTPUT_DIR / "confusion_matrix_logistic.png"
RF_CM_FILE = OUTPUT_DIR / "confusion_matrix_random_forest.png"
ROC_FILE = OUTPUT_DIR / "roc_curve.png"

def main():
    if not METRICS_FILE.exists():
        raise FileNotFoundError(f"Missing metrics file: {METRICS_FILE}")
    if not PREDICTIONS_FILE.exists():
        raise FileNotFoundError(f"Missing predictions file: {PREDICTIONS_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(METRICS_FILE, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    df = pd.read_csv(PREDICTIONS_FILE)
    y_true = df["true_label_num"]

    # Logistic confusion matrix
    lr_cm = confusion_matrix(y_true, df["lr_pred"])
    disp = ConfusionMatrixDisplay(confusion_matrix=lr_cm, display_labels=["benign", "malware"])
    disp.plot()
    plt.title("Logistic Regression Confusion Matrix")
    plt.savefig(LR_CM_FILE, bbox_inches="tight")
    plt.close()

    # RF confusion matrix
    rf_cm = confusion_matrix(y_true, df["rf_pred"])
    disp = ConfusionMatrixDisplay(confusion_matrix=rf_cm, display_labels=["benign", "malware"])
    disp.plot()
    plt.title("Random Forest Confusion Matrix")
    plt.savefig(RF_CM_FILE, bbox_inches="tight")
    plt.close()

    # ROC curve
    lr_fpr, lr_tpr, _ = roc_curve(y_true, df["lr_prob_malware"])
    rf_fpr, rf_tpr, _ = roc_curve(y_true, df["rf_prob_malware"])

    plt.figure()
    plt.plot(lr_fpr, lr_tpr, label=f"Logistic Regression (AUC={auc(lr_fpr, lr_tpr):.3f})")
    plt.plot(rf_fpr, rf_tpr, label=f"Random Forest (AUC={auc(rf_fpr, rf_tpr):.3f})")
    plt.plot([0, 1], [0, 1], linestyle="--")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Curve")
    plt.legend()
    plt.savefig(ROC_FILE, bbox_inches="tight")
    plt.close()

    report_lines = [
        "Model Evaluation Report",
        "=======================",
        "",
        f"Train size: {metrics['train_size']}",
        f"Test size: {metrics['test_size']}",
        "",
        "Logistic Regression Metrics:",
    ]
    for k, v in metrics["logistic_regression"].items():
        report_lines.append(f"  {k}: {v:.4f}")

    report_lines.append("")
    report_lines.append("Random Forest Metrics:")
    for k, v in metrics["random_forest"].items():
        report_lines.append(f"  {k}: {v:.4f}")

    report_lines.append("")
    report_lines.append(f"Saved: {LR_CM_FILE}")
    report_lines.append(f"Saved: {RF_CM_FILE}")
    report_lines.append(f"Saved: {ROC_FILE}")

    REPORT_FILE.write_text("\n".join(report_lines), encoding="utf-8")

    print("Saved evaluation report to:", REPORT_FILE)
    print("Saved confusion matrices and ROC curve to outputs/")

if __name__ == "__main__":
    main()