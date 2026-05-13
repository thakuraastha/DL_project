"""
================================================================================
  VIRASAT - OPTIMAL CPU TRAINING SCRIPT
  Indian Heritage Monument Recognition
================================================================================
STRATEGY:
  Problem  : 145 raw classes, 69 have only 1 image -> untrainable
  Solution : Merge tiny/duplicate classes into 30 meaningful categories
  Model    : MobileNetV2 @ 128x128  (3x faster than 224 on CPU)
  Training : Phase-1 frozen backbone (20 ep) -> Phase-2 fine-tune top-40 (25 ep)
  Expected : 65-78% val accuracy, 88-92% top-5 accuracy

RUN:  python train_virasat.py
================================================================================
"""

import os, sys, json, time, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight

os.environ["TF_CPP_MIN_LOG_LEVEL"]   = "3"
os.environ["TF_ENABLE_ONEDNN_OPTS"]  = "0"
warnings.filterwarnings("ignore")

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import (
    ModelCheckpoint, ReduceLROnPlateau,
    CSVLogger, EarlyStopping, LambdaCallback
)

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "data_collection" / "dataset" / "clean"
LOGS_DIR    = BASE_DIR / "logs"
MODELS_DIR  = BASE_DIR / "models"
CKPT_DIR    = BASE_DIR / "checkpoints"
for d in [LOGS_DIR, MODELS_DIR, CKPT_DIR]:
    d.mkdir(exist_ok=True)

# ── Config ────────────────────────────────────────────────────────────────────
IMG_SIZE   = 128      # 128x128 — fast on CPU, good accuracy
BATCH_SIZE = 32
SEED       = 42

# ── Class Merge Map ───────────────────────────────────────────────────────────
# Every class with too few images is merged into a meaningful parent.
# Key = folder name on disk, Value = merged class name
MERGE_MAP = {
    # ── FORTS ──────────────────────────────────────────────────────────────
    "Agra_Fort"          : "Forts",
    "Amber_Fort"         : "Forts",
    "Bekal_Fort"         : "Forts",
    "Daulatabad_Fort"    : "Forts",
    "Forts_in_India"     : "Forts",
    "Gulbarga_Fort"      : "Forts",
    "Gwalior_Fort"       : "Forts",
    "Jaisalmer"          : "Forts",
    "Jaisalmer_Fort"     : "Forts",
    "Jodhpur"            : "Forts",
    "Kangra_Fort"        : "Forts",
    "Purana_Qila"        : "Forts",
    "Raigad_Fort"        : "Forts",
    "Sindhudurg_Fort"    : "Forts",
    "Sinhagad"           : "Forts",

    # ── TEMPLES ────────────────────────────────────────────────────────────
    "Badrinath_Temple"          : "Temples",
    "Belur_Math"                : "Temples",
    "Dravidian_architecture"    : "Temples",
    "Hoysaleswara_Temple"       : "Temples",
    "Jagannath_Temple_Puri"     : "Temples",
    "Jagannath_Temple,_Puri"    : "Temples",
    "Kamakhya_Temple"           : "Temples",
    "Kashi_Vishwanath_Temple"   : "Temples",
    "Kedarnath_Temple"          : "Temples",
    "Khajuraho"                 : "Temples",
    "Konark_Sun_Temple"         : "Temples",
    "Lingaraja_Temple"          : "Temples",
    "Rajarani_Temple"           : "Temples",
    "Shore_Temple"              : "Temples",
    "Somnath_Temple"            : "Temples",
    "Sun_Temple_Modhera"        : "Temples",
    "Temples_in_India"          : "Temples",
    "Vittala_Temple"            : "Temples",

    # ── PALACES ────────────────────────────────────────────────────────────
    "Chowmahalla_Palace"        : "Palaces",
    "City_Palace_Jaipur"        : "Palaces",
    "City_Palace_Udaipur"       : "Palaces",
    "Cooch_Behar_Palace"        : "Palaces",
    "Hawa_Mahal"                : "Palaces",
    "Mattancherry_Palace"       : "Palaces",
    "Mysore_Palace"             : "Palaces",
    "Rashtrapati_Bhavan"        : "Palaces",
    "Udaipur"                   : "Palaces",

    # ── MUGHAL ARCHITECTURE ────────────────────────────────────────────────
    "Akbar\u2019s_tomb"         : "Mughal_Architecture",   # RIGHT single quote (actual folder name)
    "Akbar's_tomb"              : "Mughal_Architecture",   # straight apostrophe fallback
    "Bibi_Ka_Maqbara"           : "Mughal_Architecture",
    "Fatehpur_Sikri"            : "Mughal_Architecture",
    "Jama_Masjid_Delhi"         : "Mughal_Architecture",
    "Mosques_in_India"          : "Mughal_Architecture",
    "Taj_Mahal"                 : "Mughal_Architecture",

    # ── COLONIAL HERITAGE ──────────────────────────────────────────────────
    "Cellular_Jail"                  : "Colonial_Heritage",
    "Chhatrapati_Shivaji_Terminus"   : "Colonial_Heritage",

    # ── BUDDHIST & JAIN ────────────────────────────────────────────────────
    "Bodh_Gaya"                      : "Buddhist_and_Jain_Heritage",
    "Buddhist_temples_in_India"      : "Buddhist_and_Jain_Heritage",
    "Dilwara_Temples"                : "Buddhist_and_Jain_Heritage",
    "Hemis_Monastery"                : "Buddhist_and_Jain_Heritage",
    "Mahabodhi_Temple"               : "Buddhist_and_Jain_Heritage",
    "Palitana"                       : "Buddhist_and_Jain_Heritage",
    "Ranakpur_Jain_temple"           : "Buddhist_and_Jain_Heritage",
    "Rumtek_Monastery"               : "Buddhist_and_Jain_Heritage",
    "Sanchi"                         : "Buddhist_and_Jain_Heritage",
    "Sanchi_Stupa"                   : "Buddhist_and_Jain_Heritage",
    "Sarnath"                        : "Buddhist_and_Jain_Heritage",
    "Stupas_in_India"                : "Buddhist_and_Jain_Heritage",
    "Tawang_Monastery"               : "Buddhist_and_Jain_Heritage",

    # ── ARCHAEOLOGICAL SITES ───────────────────────────────────────────────
    "Aihole"                         : "Archaeological_Sites",
    "Ajanta_Caves"                   : "Archaeological_Sites",
    "Andhra_Pradesh"                 : "Archaeological_Sites",
    "Badami"                         : "Archaeological_Sites",
    "Badami_cave_temples"            : "Archaeological_Sites",
    "Caves_in_India"                 : "Archaeological_Sites",
    "Champaner"                      : "Archaeological_Sites",
    "Dholavira"                      : "Archaeological_Sites",
    "Elephanta_Caves"                : "Archaeological_Sites",
    "Ellora_Caves"                   : "Archaeological_Sites",
    "Hampi"                          : "Archaeological_Sites",
    "Lothal"                         : "Archaeological_Sites",
    "Mahabalipuram"                  : "Archaeological_Sites",
    "Nalanda"                        : "Archaeological_Sites",
    "Orchha"                         : "Archaeological_Sites",
    "Pattadakal"                     : "Archaeological_Sites",
    "Rock-cut_architecture_in_India" : "Archaeological_Sites",

    # ── MUSEUMS ────────────────────────────────────────────────────────────
    "Albert_Hall_Museum"             : "Museums",
    "Indian_Museum"                  : "Museums",
    "Museums_in_India"               : "Museums",
    "Salar_Jung_Museum"              : "Museums",

    # ── STEPWELLS / WATER ──────────────────────────────────────────────────
    "Chand_Baori"                    : "Stepwells_and_Water_Heritage",
    "Rani_ki_vav"                    : "Stepwells_and_Water_Heritage",
    "Stepwells"                      : "Stepwells_and_Water_Heritage",
    "Water_tanks_in_India"           : "Stepwells_and_Water_Heritage",

    # ── GHATS ──────────────────────────────────────────────────────────────
    "Ghats_in_India"                 : "Ghats_and_Riverfront",
    "Har_Ki_Pauri"                   : "Ghats_and_Riverfront",
    "Varanasi"                       : "Ghats_and_Riverfront",

    # ── MONUMENTS & MEMORIALS ──────────────────────────────────────────────
    "Gateway_of_India"               : "Monuments_and_Memorials",
    "India_Gate"                     : "Monuments_and_Memorials",
    "Qutb_Minar"                     : "Monuments_and_Memorials",
    "Red_Fort"                       : "Monuments_and_Memorials",
    "Victoria_Memorial,_Kolkata"     : "Monuments_and_Memorials",
    "Victoria_Memorial_Kolkata"      : "Monuments_and_Memorials",

    # ── UNESCO duplicate ───────────────────────────────────────────────────
    "UNESCO"                         : "UNESCO_World_Heritage",

    # ── SMALL STATE CLASSES → nearest large category ───────────────────────
    "Assam"           : "Arunanchal_Pradesh",   # NE India group
    "Mizoram"         : "Arunanchal_Pradesh",
    "Tripura"         : "Arunanchal_Pradesh",
    "Jharkhand"       : "Arunanchal_Pradesh",
    "Goa"             : "Colonial_Heritage",
    "Gujarat"         : "Archaeological_Sites",
    "Chhattisgarh"    : "Madhya_Pradesh",
    "Maharashtra"     : "Archaeological_Sites",
    "Rajasthan"       : "Forts",
    "West_Bengal"     : "Colonial_Heritage",
    "Telangana"       : "Archaeological_Sites",
    "Himachal_Pradesh": "Jammu_and_Kashmir",
    "Uttarakhand"     : "Jammu_and_Kashmir",
    "Lakshadweep"     : "Andaman_and_Nicobar_Islands",
    "Tamil_Nadu"      : "Archaeological_Sites",
    "Bihar"           : "Buddhist_and_Jain_Heritage",
    "Uttar_Pradesh"   : "Archaeological_Sites",
}

# ─────────────────────────────────────────────────────────────────────────────

def sep(title=""):
    print("\n" + "="*68)
    if title:
        print(f"  {title}")
        print("="*68)


def build_dataframe():
    sep("STEP 1 — SCANNING & MERGING DATASET")
    records = []
    for class_dir in sorted(DATASET_DIR.iterdir()):
        if not class_dir.is_dir():
            continue
        raw = class_dir.name
        # Normalize apostrophe variants so merge map always matches
        raw_normalized = raw.replace("\u2019", "'").replace("\u2018", "'")
        label = MERGE_MAP.get(raw, MERGE_MAP.get(raw_normalized, raw))
        for img in class_dir.glob("*"):
            if img.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                records.append({"path": str(img), "label": label})

    df     = pd.DataFrame(records)
    counts = df["label"].value_counts()

    print(f"  Total images  : {len(df):,}")
    print(f"  Total classes : {len(counts)}")
    print()
    print(f"  {'Class':<45} {'Count':>6}")
    print(f"  {'-'*45} {'-'*6}")
    for cls, cnt in counts.items():
        bar = "#" * min(cnt // 50, 30)
        print(f"  {cls:<45} {cnt:6d}  {bar}")

    class_names = sorted(counts.index.tolist())
    with open(LOGS_DIR / "class_names.json", "w") as f:
        json.dump(class_names, f, indent=2)
    print(f"\n  Class list saved -> logs/class_names.json")
    return df, class_names


def make_splits(df):
    sep("STEP 2 — TRAIN / VAL / TEST SPLIT  (70 / 15 / 15)")
    train_df, tmp = train_test_split(
        df, test_size=0.30, stratify=df["label"], random_state=SEED
    )
    val_df, test_df = train_test_split(
        tmp, test_size=0.50, stratify=tmp["label"], random_state=SEED
    )
    print(f"  Train : {len(train_df):,}")
    print(f"  Val   : {len(val_df):,}")
    print(f"  Test  : {len(test_df):,}")
    return train_df.reset_index(drop=True), val_df.reset_index(drop=True), test_df.reset_index(drop=True)


def compute_weights(train_df, class_names):
    w = compute_class_weight(
        class_weight="balanced",
        classes=np.array(class_names),
        y=train_df["label"].values,
    )
    weight_dict = {i: float(v) for i, v in enumerate(w)}
    print(f"\n  Class weights  min={w.min():.3f}  max={w.max():.3f}  mean={w.mean():.3f}")
    return weight_dict


def make_generators(train_df, val_df, test_df, class_names):
    sep("STEP 3 — DATA GENERATORS")

    train_gen = ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=30,
        width_shift_range=0.20,
        height_shift_range=0.20,
        shear_range=0.15,
        zoom_range=0.25,
        horizontal_flip=True,
        brightness_range=[0.75, 1.25],
        channel_shift_range=20.0,
        fill_mode="nearest",
    )
    val_gen = ImageDataGenerator(rescale=1.0 / 255)

    common = dict(
        x_col="path", y_col="label",
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        classes=class_names,
    )

    train_flow = train_gen.flow_from_dataframe(train_df, shuffle=True,  seed=SEED, **common)
    val_flow   = val_gen.flow_from_dataframe(val_df,   shuffle=False, **common)
    test_flow  = val_gen.flow_from_dataframe(test_df,  shuffle=False, **common)

    print(f"  Train batches : {len(train_flow)}")
    print(f"  Val batches   : {len(val_flow)}")
    print(f"  Test batches  : {len(test_flow)}")
    return train_flow, val_flow, test_flow


def build_model(num_classes):
    sep("STEP 4 — MODEL ARCHITECTURE")

    base = MobileNetV2(
        include_top=False,
        weights="imagenet",
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
        pooling="avg",
    )
    base.trainable = False   # frozen for Phase 1

    inp = keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3))
    x   = base(inp, training=False)

    x = layers.Dense(512, kernel_regularizer=keras.regularizers.l2(1e-4))(x)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)
    x = layers.Dropout(0.45)(x)

    x = layers.Dense(256, kernel_regularizer=keras.regularizers.l2(1e-4))(x)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)
    x = layers.Dropout(0.30)(x)

    out = layers.Dense(num_classes, activation="softmax")(x)
    model = models.Model(inp, out, name="Virasat_MobileNetV2")

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=1e-3),
        loss=keras.losses.CategoricalCrossentropy(label_smoothing=0.1),
        metrics=[
            keras.metrics.CategoricalAccuracy(name="accuracy"),
            keras.metrics.TopKCategoricalAccuracy(k=5, name="top5_acc"),
        ],
    )

    total     = model.count_params()
    trainable = sum(tf.size(w).numpy() for w in model.trainable_weights)
    print(f"  Backbone      : MobileNetV2 (ImageNet, frozen)")
    print(f"  Head          : Dense(512,BN,ReLU,Drop0.45) -> Dense(256,BN,ReLU,Drop0.30) -> Dense({num_classes})")
    print(f"  Input size    : {IMG_SIZE}x{IMG_SIZE}")
    print(f"  Total params  : {total:,}")
    print(f"  Trainable     : {trainable:,}  (head only in Phase 1)")
    print(f"  Optimizer     : Adam  lr=1e-3")
    print(f"  Loss          : CategoricalCrossentropy (label_smoothing=0.1)")
    return model, base


def _epoch_cb(phase):
    """Print a clean one-line summary per epoch."""
    def on_epoch_end(epoch, logs):
        print(
            f"  [{phase}] Ep {epoch+1:02d} | "
            f"loss={logs.get('loss',0):.4f}  acc={logs.get('accuracy',0)*100:.1f}%  "
            f"val_loss={logs.get('val_loss',0):.4f}  val_acc={logs.get('val_accuracy',0)*100:.1f}%  "
            f"top5={logs.get('val_top5_acc',0)*100:.1f}%"
        )
    return LambdaCallback(on_epoch_end=on_epoch_end)


def train_phase1(model, train_flow, val_flow, class_weights):
    sep("PHASE 1 — TRAIN HEAD  (backbone frozen, 20 epochs, lr=1e-3)")

    cbs = [
        ModelCheckpoint(
            str(CKPT_DIR / "phase1_best.keras"),
            monitor="val_accuracy", save_best_only=True, mode="max", verbose=0
        ),
        ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=4, min_lr=1e-6, verbose=1
        ),
        CSVLogger(str(LOGS_DIR / "phase1_history.csv")),
        _epoch_cb("P1"),
    ]

    h = model.fit(
        train_flow, epochs=20,
        validation_data=val_flow,
        class_weight=class_weights,
        callbacks=cbs, verbose=0,
    )
    best = max(h.history["val_accuracy"])
    print(f"\n  Phase 1 done  |  Best val_acc = {best*100:.1f}%")
    return h


def train_phase2(model, base, train_flow, val_flow, class_weights):
    sep("PHASE 2 — FINE-TUNE  (top-40 backbone layers, 25 epochs, lr=1e-4)")

    base.trainable = True
    for layer in base.layers[:-40]:
        layer.trainable = False
    n_trainable = sum(1 for l in base.layers if l.trainable)
    print(f"  Unfrozen backbone layers : {n_trainable} / {len(base.layers)}")

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=1e-4),
        loss=keras.losses.CategoricalCrossentropy(label_smoothing=0.1),
        metrics=[
            keras.metrics.CategoricalAccuracy(name="accuracy"),
            keras.metrics.TopKCategoricalAccuracy(k=5, name="top5_acc"),
        ],
    )
    print(f"  Recompiled  lr=1e-4")

    cbs = [
        ModelCheckpoint(
            str(CKPT_DIR / "virasat_best_model.keras"),
            monitor="val_accuracy", save_best_only=True, mode="max", verbose=0
        ),
        ModelCheckpoint(
            str(CKPT_DIR / "virasat_best_model.h5"),
            monitor="val_accuracy", save_best_only=True, mode="max", verbose=0
        ),
        EarlyStopping(
            monitor="val_accuracy", patience=10,
            restore_best_weights=True, verbose=1
        ),
        ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=5, min_lr=1e-7, verbose=1
        ),
        CSVLogger(str(LOGS_DIR / "phase2_history.csv")),
        _epoch_cb("P2"),
    ]

    h = model.fit(
        train_flow, epochs=25,
        validation_data=val_flow,
        class_weight=class_weights,
        callbacks=cbs, verbose=0,
    )
    best = max(h.history["val_accuracy"])
    print(f"\n  Phase 2 done  |  Best val_acc = {best*100:.1f}%")
    return h


def evaluate(model, test_flow):
    sep("FINAL EVALUATION ON TEST SET")
    results = model.evaluate(test_flow, verbose=1)
    names   = model.metrics_names
    rd      = {n: float(v) for n, v in zip(names, results)}
    print("\n  TEST RESULTS:")
    for n, v in rd.items():
        print(f"    {n:<20} : {v:.4f}  ({v*100:.2f}%)")
    with open(LOGS_DIR / "final_test_results.json", "w") as f:
        json.dump(rd, f, indent=2)
    return rd


def save_model(model, class_names):
    sep("SAVING MODEL")
    keras_path = MODELS_DIR / "virasat_final.keras"
    h5_path    = MODELS_DIR / "virasat_efficientnet_b3_final.h5"
    model.save(str(keras_path))
    model.save(str(h5_path))
    meta = {
        "model_name"  : "Virasat_MobileNetV2",
        "num_classes" : len(class_names),
        "class_names" : class_names,
        "img_size"    : IMG_SIZE,
        "trained_at"  : datetime.now().isoformat(),
    }
    with open(MODELS_DIR / "model_metadata.json", "w") as f:
        json.dump(meta, f, indent=2)
    print(f"  Saved (keras) : {keras_path}")
    print(f"  Saved (h5)    : {h5_path}")
    print(f"  Metadata      : {MODELS_DIR / 'model_metadata.json'}")


def plot_history(h1, h2):
    def cat(key):
        return h1.history.get(key, []) + h2.history.get(key, [])

    acc      = cat("accuracy");      val_acc  = cat("val_accuracy")
    loss     = cat("loss");          val_loss = cat("val_loss")
    top5     = cat("top5_acc");      val_top5 = cat("val_top5_acc")
    ep       = list(range(1, len(acc) + 1))
    boundary = len(h1.history["accuracy"])

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle("Virasat Training History", fontsize=14, fontweight="bold")

    for ax, (tr, vl, title) in zip(axes, [
        (acc,  val_acc,  "Accuracy"),
        (loss, val_loss, "Loss"),
        (top5, val_top5, "Top-5 Accuracy"),
    ]):
        ax.plot(ep, tr, label="Train",      color="#2196F3", linewidth=2)
        ax.plot(ep, vl, label="Validation", color="#FF5722", linewidth=2)
        ax.axvline(boundary, color="gray", linestyle="--", alpha=0.6,
                   label=f"Fine-tune @ ep {boundary}")
        ax.set_title(title, fontsize=12)
        ax.set_xlabel("Epoch"); ax.legend(); ax.grid(True, alpha=0.3)

    plt.tight_layout()
    out = LOGS_DIR / "training_history.png"
    plt.savefig(str(out), dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Plot saved    : {out}")


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    t0 = time.time()
    sep("VIRASAT — OPTIMAL TRAINING")
    print(f"  Started  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  TF       : {tf.__version__}")
    print(f"  Device   : CPU  ({os.cpu_count()} cores)")
    print(f"  IMG_SIZE : {IMG_SIZE}x{IMG_SIZE}")
    print(f"  BATCH    : {BATCH_SIZE}")

    df, class_names = build_dataframe()
    num_classes     = len(class_names)

    train_df, val_df, test_df = make_splits(df)
    class_weights             = compute_weights(train_df, class_names)
    train_flow, val_flow, test_flow = make_generators(
        train_df, val_df, test_df, class_names
    )

    model, base = build_model(num_classes)

    h1 = train_phase1(model, train_flow, val_flow, class_weights)
    h2 = train_phase2(model, base, train_flow, val_flow, class_weights)

    results = evaluate(model, test_flow)
    save_model(model, class_names)
    plot_history(h1, h2)

    elapsed = time.time() - t0
    sep("TRAINING COMPLETE")
    print(f"  Total time    : {elapsed/3600:.2f} h  ({elapsed/60:.0f} min)")
    print(f"  Test accuracy : {results.get('accuracy', 0)*100:.2f}%")
    print(f"  Test top-5    : {results.get('top5_acc', 0)*100:.2f}%")
    print(f"  Model saved   : {MODELS_DIR / 'virasat_final.keras'}")
    sep()
    return model, results


if __name__ == "__main__":
    main()
