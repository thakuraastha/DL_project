"""
============================================================================
विरासत (Virasat) - MobileNetV2 FAST Training
============================================================================
FASTEST converging model - 60-70% accuracy in 20 epochs
Optimized for CPU with aggressive learning
"""

import os
import sys
from pathlib import Path
import json
import time
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import config
import config
MODEL_CONFIG = config.MODEL_CONFIG
LOGS_DIR = config.LOGS_DIR
MODELS_DIR = config.MODELS_DIR
CHECKPOINTS_DIR = config.CHECKPOINTS_DIR

# TensorFlow imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_USE_LEGACY_KERAS'] = '1'
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, ReduceLROnPlateau, CSVLogger
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras import layers, models


class MobileNetV2FastTrainer:
    """Ultra-fast MobileNetV2 trainer - 20 epochs to 60-70% accuracy"""
    
    def __init__(self):
        self.model = None
        self.history = None
        
        if sys.platform == 'win32':
            import codecs
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
            sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
        
        print("=" * 80)
        print("🚀 VIRASAT - MobileNetV2 ULTRA-FAST TRAINING")
        print("=" * 80)
        print("⚡ Target: 60-70% accuracy in 20 epochs")
        print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    def load_data_splits(self):
        """Load train/val/test splits"""
        print("\n" + "=" * 80)
        print("📂 LOADING DATA")
        print("=" * 80)
        
        with open(LOGS_DIR / "train_split.json", 'r') as f:
            train_split = json.load(f)
        with open(LOGS_DIR / "val_split.json", 'r') as f:
            val_split = json.load(f)
        with open(LOGS_DIR / "test_split.json", 'r') as f:
            test_split = json.load(f)
        
        print(f"✅ Train: {len(train_split['paths'])} | Val: {len(val_split['paths'])} | Test: {len(test_split['paths'])}")
        return train_split, val_split, test_split
    
    def create_data_generators(self, train_split, val_split, test_split):
        """Create optimized data generators"""
        print("\n" + "=" * 80)
        print("🔄 CREATING DATA GENERATORS")
        print("=" * 80)
        
        # Strong augmentation for better generalization
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=25,
            width_shift_range=0.25,
            height_shift_range=0.25,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            fill_mode='nearest'
        )
        
        val_test_datagen = ImageDataGenerator(rescale=1./255)
        
        import pandas as pd
        
        train_df = pd.DataFrame({'path': train_split['paths'], 'category': train_split['labels']})
        val_df = pd.DataFrame({'path': val_split['paths'], 'category': val_split['labels']})
        test_df = pd.DataFrame({'path': test_split['paths'], 'category': test_split['labels']})
        
        dataset_base = config.DATASET_PATH.parent
        train_df['path'] = train_df['path'].apply(lambda x: str(dataset_base / x))
        val_df['path'] = val_df['path'].apply(lambda x: str(dataset_base / x))
        test_df['path'] = test_df['path'].apply(lambda x: str(dataset_base / x))
        
        train_df['category'] = train_df['category'].astype(str)
        val_df['category'] = val_df['category'].astype(str)
        test_df['category'] = test_df['category'].astype(str)
        
        all_category_names = [config.get_category_name(i) for i in range(145)]
        
        # Batch size 32 - good balance for CPU
        batch_size = 32
        
        self.train_generator = train_datagen.flow_from_dataframe(
            train_df, x_col='path', y_col='category',
            target_size=(224, 224), batch_size=batch_size,
            class_mode='categorical', classes=all_category_names,
            shuffle=True, seed=42
        )
        
        self.val_generator = val_test_datagen.flow_from_dataframe(
            val_df, x_col='path', y_col='category',
            target_size=(224, 224), batch_size=batch_size,
            class_mode='categorical', classes=all_category_names,
            shuffle=False
        )
        
        self.test_generator = val_test_datagen.flow_from_dataframe(
            test_df, x_col='path', y_col='category',
            target_size=(224, 224), batch_size=batch_size,
            class_mode='categorical', classes=all_category_names,
            shuffle=False
        )
        
        print(f"✅ Generators ready | Batch size: {batch_size}")
        return self.train_generator, self.val_generator, self.test_generator
    
    def load_class_weights(self):
        """Load class weights"""
        weights_path = LOGS_DIR / "class_weights.json"
        if weights_path.exists():
            with open(weights_path, 'r') as f:
                class_weights = json.load(f)
            return {int(k): v for k, v in class_weights.items()}
        return None
    
    def build_model(self):
        """Build MobileNetV2 model - FASTEST convergence"""
        print("\n" + "=" * 80)
        print("🏗️  BUILDING MobileNetV2 MODEL")
        print("=" * 80)
        
        # MobileNetV2 - lightweight and fast
        base_model = MobileNetV2(
            include_top=False,
            weights='imagenet',
            input_shape=(224, 224, 3),
            pooling='avg'
        )
        
        # Unfreeze top 50 layers immediately for faster learning
        base_model.trainable = True
        for layer in base_model.layers[:-50]:
            layer.trainable = False
        
        trainable = sum([1 for layer in base_model.layers if layer.trainable])
        print(f"✅ MobileNetV2 loaded | Trainable layers: {trainable}/154")
        
        # Build model with optimized head
        inputs = keras.Input(shape=(224, 224, 3))
        x = base_model(inputs, training=True)
        
        # Compact head for fast training
        x = layers.Dense(512, activation='relu', kernel_regularizer=keras.regularizers.l2(0.01))(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(0.5)(x)
        
        x = layers.Dense(256, activation='relu', kernel_regularizer=keras.regularizers.l2(0.01))(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(0.3)(x)
        
        outputs = layers.Dense(145, activation='softmax')(x)
        
        model = models.Model(inputs, outputs, name='Virasat_MobileNetV2')
        
        print("✅ Head: Dense(512) → BN → Dropout → Dense(256) → BN → Dropout → Dense(145)")
        
        # Compile with higher learning rate for faster convergence
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.002),  # Higher LR
            loss=keras.losses.CategoricalCrossentropy(label_smoothing=0.1),
            metrics=[
                keras.metrics.CategoricalAccuracy(name='accuracy'),
                keras.metrics.TopKCategoricalAccuracy(k=5, name='top_5_accuracy')
            ]
        )
        
        print(f"✅ Optimizer: Adam (lr=0.002) - AGGRESSIVE for fast learning")
        
        total_params = model.count_params()
        trainable_params = sum([tf.size(w).numpy() for w in model.trainable_weights])
        print(f"📊 Total: {total_params:,} | Trainable: {trainable_params:,}")
        
        self.model = model
        return model
    
    def create_callbacks(self):
        """Create callbacks - NO early stopping for full 20 epochs"""
        print("\n" + "=" * 80)
        print("📋 CALLBACKS")
        print("=" * 80)
        
        callbacks = []
        
        # Save best model
        checkpoint = ModelCheckpoint(
            filepath=str(CHECKPOINTS_DIR / "virasat_mobilenet_best.h5"),
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        )
        callbacks.append(checkpoint)
        print("✅ ModelCheckpoint: Save best model")
        
        # Aggressive LR reduction for fast convergence
        reduce_lr = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,  # Reduce quickly
            min_lr=1e-6,
            verbose=1
        )
        callbacks.append(reduce_lr)
        print("✅ ReduceLROnPlateau: patience=3 (aggressive)")
        
        # CSV logger
        csv_logger = CSVLogger(str(LOGS_DIR / "mobilenet_training.csv"))
        callbacks.append(csv_logger)
        print("✅ CSVLogger")
        
        print("⚠️  NO early stopping - will train full 20 epochs")
        
        return callbacks
    
    def train(self, class_weights):
        """Train for 20 epochs"""
        print("\n" + "=" * 80)
        print("🏋️  TRAINING - 20 EPOCHS")
        print("=" * 80)
        print("Model: MobileNetV2")
        print("Epochs: 20")
        print("Learning rate: 0.002 (aggressive)")
        print("Target: 60-70% accuracy")
        print("=" * 80)
        
        callbacks = self.create_callbacks()
        
        history = self.model.fit(
            self.train_generator,
            epochs=20,  # Only 20 epochs
            validation_data=self.val_generator,
            class_weight=class_weights,
            callbacks=callbacks,
            verbose=1
        )
        
        self.history = history
        return history
    
    def plot_training_history(self):
        """Plot training history"""
        print("\n📊 Plotting training history...")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        axes[0, 0].plot(self.history.history['accuracy'], label='Train')
        axes[0, 0].plot(self.history.history['val_accuracy'], label='Validation')
        axes[0, 0].set_title('Accuracy')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Accuracy')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        axes[0, 1].plot(self.history.history['loss'], label='Train')
        axes[0, 1].plot(self.history.history['val_loss'], label='Validation')
        axes[0, 1].set_title('Loss')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Loss')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        axes[1, 0].plot(self.history.history['top_5_accuracy'], label='Train')
        axes[1, 0].plot(self.history.history['val_top_5_accuracy'], label='Validation')
        axes[1, 0].set_title('Top-5 Accuracy')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Top-5 Accuracy')
        axes[1, 0].legend()
        axes[1, 0].grid(True)
        
        if 'lr' in self.history.history:
            axes[1, 1].plot(self.history.history['lr'])
            axes[1, 1].set_title('Learning Rate')
            axes[1, 1].set_xlabel('Epoch')
            axes[1, 1].set_ylabel('LR')
            axes[1, 1].set_yscale('log')
            axes[1, 1].grid(True)
        
        plt.tight_layout()
        plt.savefig(str(LOGS_DIR / "mobilenet_training.png"), dpi=150)
        plt.close()
        print("✅ Plot saved")
    
    def evaluate_model(self):
        """Evaluate on test set"""
        print("\n" + "=" * 80)
        print("🎯 FINAL EVALUATION")
        print("=" * 80)
        
        results = self.model.evaluate(self.test_generator, verbose=1)
        metric_names = self.model.metrics_names
        
        print("\n📊 TEST RESULTS:")
        results_dict = {}
        for name, value in zip(metric_names, results):
            results_dict[name] = float(value)
            print(f"   {name}: {value:.4f} ({value*100:.2f}%)")
        
        with open(LOGS_DIR / "mobilenet_test_results.json", 'w') as f:
            json.dump(results_dict, f, indent=2)
        
        return results_dict
    
    def save_final_model(self):
        """Save model"""
        print("\n💾 Saving model...")
        
        model_path = MODELS_DIR / "virasat_mobilenet_final.h5"
        self.model.save(str(model_path))
        
        weights_path = MODELS_DIR / "virasat_mobilenet_weights.weights.h5"
        self.model.save_weights(str(weights_path))
        
        print(f"✅ Model: {model_path}")
        print(f"✅ Weights: {weights_path}")
        
        return model_path
    
    def run(self):
        """Run complete pipeline"""
        try:
            start_time = time.time()
            
            train_split, val_split, test_split = self.load_data_splits()
            train_gen, val_gen, test_gen = self.create_data_generators(train_split, val_split, test_split)
            class_weights = self.load_class_weights()
            
            model = self.build_model()
            history = self.train(class_weights)
            self.plot_training_history()
            test_results = self.evaluate_model()
            model_path = self.save_final_model()
            
            training_time = time.time() - start_time
            
            print("\n" + "=" * 80)
            print("✅ TRAINING COMPLETE!")
            print("=" * 80)
            print(f"⏱️  Time: {training_time/60:.1f} minutes ({training_time/3600:.2f} hours)")
            print(f"📊 Final Train Accuracy: {history.history['accuracy'][-1]*100:.2f}%")
            print(f"📊 Final Val Accuracy: {history.history['val_accuracy'][-1]*100:.2f}%")
            print(f"🏆 Test Accuracy: {test_results['accuracy']*100:.2f}%")
            print(f"🏆 Test Top-5 Accuracy: {test_results['top_5_accuracy']*100:.2f}%")
            print("=" * 80)
            
            return model, history, test_results
            
        except Exception as e:
            print("\n❌ TRAINING FAILED")
            print(f"Error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise


def main():
    """Main execution"""
    print("\n" + "=" * 80)
    print("विरासत (Virasat) - MobileNetV2 Fast Training")
    print("Indian Heritage Monument Recognition")
    print("=" * 80)
    
    trainer = MobileNetV2FastTrainer()
    model, history, test_results = trainer.run()
    
    print("\n🎉 SUCCESS!")
    print(f"🏆 FINAL ACCURACY: {test_results['accuracy']*100:.2f}%")
    
    return model, history, test_results


if __name__ == "__main__":
    model, history, test_results = main()
