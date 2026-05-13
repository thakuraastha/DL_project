"""
================================================================================
  विरासत (Virasat) - Model Evaluation Script  (Phase 4)
================================================================================
Run after training completes:
    python scripts/evaluate_model.py

Generates:
  - Confusion matrix
  - Per-class accuracy report
  - Top-5 accuracy
  - Sample predictions
  - logs/evaluation_report.json
  - logs/confusion_matrix.png
================================================================================
"""

import os, sys, json, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

os.environ["TF_CPP_MIN_LOG_LEVEL"]  = "3"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
warnings.filterwarnings("ignore")

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

BASE_DIR    = Path(__file__).parent.parent
MODELS_DIR  = BASE_DIR / "models"
CKPT_DIR    = BASE_DIR / "checkpoints"
LOGS_DIR    = BASE_DIR / "logs"
DATASET_DIR = BASE_DIR / "data_collection" / "dataset" / "clean"

SEED = 42


def load_model_and_meta():
    """Load best available model and class names."""
    # Load class names
    meta_path = MODELS_DIR / "model_metadata.json"
    cls_path  = LOGS_DIR   / "class_names.json"

    if meta_path.exists():
        with open(meta_path) as f:
            meta = json.load(f)
        class_names = meta["class_names"]
        img_size    = meta.get("img_size", 128)
    elif cls_path.exists():
        with open(cls_path) as f:
            class_names = json.load(f)
        img_size = 128
    else:
        raise FileNotFoundError("No class_names.json or model_metadata.json found. Train first.")

    # Load model
    candidates = [
        MODELS_DIR / "virasat_final.keras",
        MODELS_DIR / "virasat_efficientnet_b3_final.h5",
        CKPT_DIR   / "virasat_best_model.keras",
        CKPT_DIR   / "virasat_best_model.h5",
    ]
    model = None
    for p in candidates:
        if p.exists():
            print(f"  Loading: {p.name}")
            model = keras.models.load_model(str(p))
            print(f"  Loaded  : {model.count_params():,} params")
            break

    if model is None:
        raise FileNotFoundError("No trained model found. Run: python train_virasat.py")

    return model, class_names, img_size


def build_test_generator(class_names, img_size):
    """Rebuild test split (same seed as training)."""
    # Rebuild the same merge map used in training
    MERGE_MAP = {
        "Agra_Fort":"Forts","Amber_Fort":"Forts","Bekal_Fort":"Forts",
        "Daulatabad_Fort":"Forts","Forts_in_India":"Forts","Gulbarga_Fort":"Forts",
        "Gwalior_Fort":"Forts","Jaisalmer":"Forts","Jaisalmer_Fort":"Forts",
        "Jodhpur":"Forts","Kangra_Fort":"Forts","Purana_Qila":"Forts",
        "Raigad_Fort":"Forts","Sindhudurg_Fort":"Forts","Sinhagad":"Forts",
        "Badrinath_Temple":"Temples","Belur_Math":"Temples","Dravidian_architecture":"Temples",
        "Hoysaleswara_Temple":"Temples","Jagannath_Temple_Puri":"Temples",
        "Jagannath_Temple,_Puri":"Temples","Kamakhya_Temple":"Temples",
        "Kashi_Vishwanath_Temple":"Temples","Kedarnath_Temple":"Temples",
        "Khajuraho":"Temples","Konark_Sun_Temple":"Temples","Lingaraja_Temple":"Temples",
        "Rajarani_Temple":"Temples","Shore_Temple":"Temples","Somnath_Temple":"Temples",
        "Sun_Temple_Modhera":"Temples","Temples_in_India":"Temples","Vittala_Temple":"Temples",
        "Chowmahalla_Palace":"Palaces","City_Palace_Jaipur":"Palaces","City_Palace_Udaipur":"Palaces",
        "Cooch_Behar_Palace":"Palaces","Hawa_Mahal":"Palaces","Mattancherry_Palace":"Palaces",
        "Mysore_Palace":"Palaces","Rashtrapati_Bhavan":"Palaces","Udaipur":"Palaces",
        "Bibi_Ka_Maqbara":"Mughal_Architecture","Fatehpur_Sikri":"Mughal_Architecture",
        "Jama_Masjid_Delhi":"Mughal_Architecture","Mosques_in_India":"Mughal_Architecture",
        "Taj_Mahal":"Mughal_Architecture",
        "Cellular_Jail":"Colonial_Heritage","Chhatrapati_Shivaji_Terminus":"Colonial_Heritage",
        "Goa":"Colonial_Heritage","West_Bengal":"Colonial_Heritage",
        "Bodh_Gaya":"Buddhist_and_Jain_Heritage","Buddhist_temples_in_India":"Buddhist_and_Jain_Heritage",
        "Dilwara_Temples":"Buddhist_and_Jain_Heritage","Hemis_Monastery":"Buddhist_and_Jain_Heritage",
        "Mahabodhi_Temple":"Buddhist_and_Jain_Heritage","Palitana":"Buddhist_and_Jain_Heritage",
        "Ranakpur_Jain_temple":"Buddhist_and_Jain_Heritage","Rumtek_Monastery":"Buddhist_and_Jain_Heritage",
        "Sanchi":"Buddhist_and_Jain_Heritage","Sanchi_Stupa":"Buddhist_and_Jain_Heritage",
        "Sarnath":"Buddhist_and_Jain_Heritage","Stupas_in_India":"Buddhist_and_Jain_Heritage",
        "Tawang_Monastery":"Buddhist_and_Jain_Heritage","Bihar":"Buddhist_and_Jain_Heritage",
        "Aihole":"Archaeological_Sites","Ajanta_Caves":"Archaeological_Sites",
        "Andhra_Pradesh":"Archaeological_Sites","Badami":"Archaeological_Sites",
        "Badami_cave_temples":"Archaeological_Sites","Caves_in_India":"Archaeological_Sites",
        "Champaner":"Archaeological_Sites","Dholavira":"Archaeological_Sites",
        "Elephanta_Caves":"Archaeological_Sites","Ellora_Caves":"Archaeological_Sites",
        "Hampi":"Archaeological_Sites","Lothal":"Archaeological_Sites",
        "Mahabalipuram":"Archaeological_Sites","Nalanda":"Archaeological_Sites",
        "Orchha":"Archaeological_Sites","Pattadakal":"Archaeological_Sites",
        "Rock-cut_architecture_in_India":"Archaeological_Sites",
        "Gujarat":"Archaeological_Sites","Maharashtra":"Archaeological_Sites",
        "Tamil_Nadu":"Archaeological_Sites","Telangana":"Archaeological_Sites",
        "Uttar_Pradesh":"Archaeological_Sites",
        "Albert_Hall_Museum":"Museums","Indian_Museum":"Museums",
        "Museums_in_India":"Museums","Salar_Jung_Museum":"Museums",
        "Chand_Baori":"Stepwells_and_Water_Heritage","Rani_ki_vav":"Stepwells_and_Water_Heritage",
        "Stepwells":"Stepwells_and_Water_Heritage","Water_tanks_in_India":"Stepwells_and_Water_Heritage",
        "Ghats_in_India":"Ghats_and_Riverfront","Har_Ki_Pauri":"Ghats_and_Riverfront",
        "Varanasi":"Ghats_and_Riverfront",
        "Gateway_of_India":"Monuments_and_Memorials","India_Gate":"Monuments_and_Memorials",
        "Qutb_Minar":"Monuments_and_Memorials","Red_Fort":"Monuments_and_Memorials",
        "Victoria_Memorial,_Kolkata":"Monuments_and_Memorials",
        "Victoria_Memorial_Kolkata":"Monuments_and_Memorials",
        "UNESCO":"UNESCO_World_Heritage",
        "Assam":"Arunanchal_Pradesh","Mizoram":"Arunanchal_Pradesh",
        "Tripura":"Arunanchal_Pradesh","Jharkhand":"Arunanchal_Pradesh",
        "Chhattisgarh":"Madhya_Pradesh",
        "Rajasthan":"Forts",
        "Himachal_Pradesh":"Jammu_and_Kashmir","Uttarakhand":"Jammu_and_Kashmir",
        "Lakshadweep":"Andaman_and_Nicobar_Islands",
    }

    records = []
    for class_dir in sorted(DATASET_DIR.iterdir()):
        if not class_dir.is_dir():
            continue
        raw   = class_dir.name
        norm  = raw.replace("\u2019", "'").replace("\u2018", "'")
        label = MERGE_MAP.get(raw, MERGE_MAP.get(norm, raw))
        for img in class_dir.glob("*"):
            if img.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                records.append({"path": str(img), "label": label})

    df = pd.DataFrame(records)
    # Only keep classes that are in our class_names list
    df = df[df["label"].isin(class_names)]

    _, tmp = train_test_split(df, test_size=0.30, stratify=df["label"], random_state=SEED)
    _, test_df = train_test_split(tmp, test_size=0.50, stratify=tmp["label"], random_state=SEED)
    test_df = test_df.reset_index(drop=True)

    gen = ImageDataGenerator(rescale=1.0 / 255)
    flow = gen.flow_from_dataframe(
        test_df,
        x_col="path", y_col="label",
        target_size=(img_size, img_size),
        batch_size=32,
        class_mode="categorical",
        classes=class_names,
        shuffle=False,
    )
    return flow, test_df


def evaluate(model, test_flow, class_names):
    """Run evaluation and generate reports."""
    print("\n  Running predictions on test set...")
    preds_raw = model.predict(test_flow, verbose=1)
    y_pred    = np.argmax(preds_raw, axis=1)
    y_true    = test_flow.classes

    # Metrics
    acc    = np.mean(y_pred == y_true)
    top5   = np.mean([y_true[i] in np.argsort(preds_raw[i])[-5:] for i in range(len(y_true))])

    print(f"\n  Test Accuracy   : {acc*100:.2f}%")
    print(f"  Top-5 Accuracy  : {top5*100:.2f}%")

    # Classification report
    report = classification_report(
        y_true, y_pred,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )
    print("\n  Per-class accuracy (top 10 and bottom 10):")
    per_class = {cls: report[cls]["precision"] for cls in class_names if cls in report}
    sorted_cls = sorted(per_class.items(), key=lambda x: x[1], reverse=True)
    print("  Best:")
    for cls, acc_c in sorted_cls[:10]:
        print(f"    {cls:<45} {acc_c*100:.1f}%")
    print("  Worst:")
    for cls, acc_c in sorted_cls[-10:]:
        print(f"    {cls:<45} {acc_c*100:.1f}%")

    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(20, 18))
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="YlOrRd",
        xticklabels=[c[:15] for c in class_names],
        yticklabels=[c[:15] for c in class_names],
        linewidths=0.5,
    )
    plt.title("Virasat - Confusion Matrix", fontsize=14, fontweight="bold")
    plt.xlabel("Predicted", fontsize=12)
    plt.ylabel("True", fontsize=12)
    plt.xticks(rotation=45, ha="right", fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()
    cm_path = LOGS_DIR / "confusion_matrix.png"
    plt.savefig(str(cm_path), dpi=150, bbox_inches="tight")
    plt.close()
    print(f"\n  Confusion matrix saved : {cm_path}")

    # Save report
    result = {
        "test_accuracy"    : float(acc),
        "top5_accuracy"    : float(top5),
        "num_test_samples" : int(len(y_true)),
        "num_classes"      : len(class_names),
        "per_class_report" : {k: v for k, v in report.items() if k in class_names},
    }
    with open(LOGS_DIR / "evaluation_report.json", "w") as f:
        json.dump(result, f, indent=2)
    print(f"  Evaluation report saved: {LOGS_DIR / 'evaluation_report.json'}")

    return result


def main():
    print("\n" + "="*68)
    print("  VIRASAT — MODEL EVALUATION")
    print("="*68)

    model, class_names, img_size = load_model_and_meta()
    test_flow, test_df           = build_test_generator(class_names, img_size)
    results                      = evaluate(model, test_flow, class_names)

    print("\n" + "="*68)
    print("  EVALUATION COMPLETE")
    print(f"  Test Accuracy  : {results['test_accuracy']*100:.2f}%")
    print(f"  Top-5 Accuracy : {results['top5_accuracy']*100:.2f}%")
    print("="*68)


if __name__ == "__main__":
    main()
