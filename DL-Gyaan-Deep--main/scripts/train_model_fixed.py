"""
============================================================================
विरासत (Virasat) - FIXED Model Training
============================================================================
Single-stage training with proper learning rate and unfrozen layers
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
TRAINING_CONFIG = config.TRAINING_CONFIG
AUGMENTATION_CONFIG = config.AUGMENTATION_CONFIG
LOGS_DIR = config.LOGS_DIR
MODELS_DIR = config.MODELS_DIR
CHECKPOINTS_DIR = config.CHECKPOINTS_DIR

# TensorFlow imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_USE_LEGACY_KERAS'] = '1'
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import (
    ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, CSVLogger
)

# Import model builder
from build_model import VirasatModel


class VirasatTrainerFixed:
    """Fixed trainer with proper parameters"""
    
    def __init__(self):
        self.model = None
        self.history = None
        self.train_generator = None
        self.val_generator = None
        self.test_generator = None
        
        # Set UTF-8 encoding for Windows
        if sys.platform == 'win32':
            import codecs
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
            sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
        
        print("=" * 80)
        print("🚀 VIRASAT FIXED MODEL TRAINING")
        print("=" * 80)
        print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    def setup_gpu(self):
        """Configure GPU settings"""
        print("\n" + "=" * 80)
        print("🎮 GPU CONFIGURATION")
        print("=" * 80)
        
        gpus = tf.config.list_physical_devices('GPU')
        
        if gpus:
            try:
                for gpu in gpus:
                    tf.config.experimental.set_memory_growth(gpu, True)
                
                print(f"✅ Found {len(gpus)} GPU(s)")
                
                if config.GPU_CONFIG['memory_limit']:
                    tf.config.set_logical_device_configuration(
                        gpus[0],
                        [tf.config.LogicalDeviceConfiguration(
                            memory_limit=config.GPU_CONFIG['memory_limit']
                        )]
                    )
                    print(f"✅ Memory limit: {config.GPU_CONFIG['memory_limit']} MB")
                
            except RuntimeError as e:
                print(f"⚠️  GPU configuration error: {e}")
        else:
            print("⚠️  No GPU found. Training will use CPU (slower).")
    
    def load_data_splits(self):
        """Load train/val/test splits"""
        print("\n" + "=" * 80)
        print("📂 LOADING DATA SPLITS")
        print("=" * 80)
        
        train_split_path = LOGS_DIR / "train_split.json"
        val_split_path = LOGS_DIR / "val_split.json"
        test_split_path = LOGS_DIR / "test_split.json"
        
        with open(train_split_path, 'r') as f:
            train_split = json.load(f)
        
        with open(val_split_path, 'r') as f:
            val_split = json.load(f)
        
        with open(test_split_path, 'r') as f:
            test_split = json.load(f)
        
        print(f"✅ Train samples: {len(train_split['paths'])}")
        print(f"✅ Validation samples: {len(val_split['paths'])}")
        print(f"✅ Test samples: {len(test_split['paths'])}")
        
        return train_split, val_split, test_split
    
    def create_data_generators(self, train_split, val_split, test_split):
        """Create data generators with augmentation"""
        print("\n" + "=" * 80)
        print("🔄 CREATING DATA GENERATORS")
        print("=" * 80)
        
        # Training data generator with augmentation
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=AUGMENTATION_CONFIG['rotation_range'],
            width_shift_range=AUGMENTATION_CONFIG['width_shift_range'],
            height_shift_range=AUGMENTATION_CONFIG['height_shift_range'],
            shear_range=AUGMENTATION_CONFIG['shear_range'],
            zoom_range=AUGMENTATION_CONFIG['zoom_range'],
            horizontal_flip=AUGMENTATION_CONFIG['horizontal_flip'],
            vertical_flip=AUGMENTATION_CONFIG['vertical_flip'],
            brightness_range=AUGMENTATION_CONFIG['brightness_range'],
            fill_mode=AUGMENTATION_CONFIG['fill_mode']
        )
        
        # Validation and test data generators
        val_test_datagen = ImageDataGenerator(rescale=1./255)
        
        import pandas as pd
        
        # Prepare dataframes
        train_df = pd.DataFrame({
            'path': train_split['paths'],
            'category': train_split['labels']
        })
        val_df = pd.DataFrame({
            'path': val_split['paths'],
            'category': val_split['labels']
        })
        test_df = pd.DataFrame({
            'path': test_split['paths'],
            'category': test_split['labels']
        })
        
        # Add full path
        dataset_base = config.DATASET_PATH.parent
        train_df['path'] = train_df['path'].apply(lambda x: str(dataset_base / x))
        val_df['path'] = val_df['path'].apply(lambda x: str(dataset_base / x))
        test_df['path'] = test_df['path'].apply(lambda x: str(dataset_base / x))
        
        # Convert to string
        train_df['category'] = train_df['category'].astype(str)
        val_df['category'] = val_df['category'].astype(str)
        test_df['category'] = test_df['category'].astype(str)
        
        # Create list of all 145 category names
        all_category_names = [config.get_category_name(i) for i in range(MODEL_CONFIG['num_classes'])]
        
        # Create generators
        self.train_generator = train_datagen.flow_from_dataframe(
            dataframe=train_df,
            x_col='path',
            y_col='category',
            target_size=(MODEL_CONFIG['input_size'], MODEL_CONFIG['input_size']),
            batch_size=TRAINING_CONFIG['batch_size'],
            class_mode='categorical',
            classes=all_category_names,
            shuffle=True,
            seed=42
        )
        
        self.val_generator = val_test_datagen.flow_from_dataframe(
            dataframe=val_df,
            x_col='path',
            y_col='category',
            target_size=(MODEL_CONFIG['input_size'], MODEL_CONFIG['input_size']),
            batch_size=TRAINING_CONFIG['batch_size'],
            class_mode='categorical',
            classes=all_category_names,
            shuffle=False
        )
        
        self.test_generator = val_test_datagen.flow_from_dataframe(
            dataframe=test_df,
            x_col='path',
            y_col='category',
            target_size=(MODEL_CONFIG['input_size'], MODEL_CONFIG['input_size']),
            batch_size=TRAINING_CONFIG['batch_size'],
            class_mode='categorical',
            classes=all_category_names,
            shuffle=False
        )
        
        print(f"✅ Training generator: {len(self.train_generator)} batches")
        print(f"✅ Validation generator: {len(self.val_generator)} batches")
        print(f"✅ Test generator: {len(self.test_generator)} batches")
        
        return self.train_generator, self.val_generator, self.test_generator
    
    def load_class_weights(self):
        """Load class weights"""
        weights_path = LOGS_DIR / "class_weights.json"
        
        if weights_path.exists():
            with open(weights_path, 'r') as f:
                class_weights = json.load(f)
            class_weights = {int(k): v for k, v in class_weights.items()}
            print(f"✅ Loaded class weights for {len(class_weights)} classes")
            return class_weights
        return None
    
    def build_and_prepare_model(self):
        """Build model and unfreeze top layers"""
        print("\n" + "=" * 80)
        print("🏗️  BUILDING MODEL")
        print("=" * 80)
        
        model_builder = VirasatModel(
            input_size=MODEL_CONFIG['input_size'],
            num_classes=MODEL_CONFIG['num_classes'],
            weights=MODEL_CONFIG['weights']
        )
        
        # Build model
        model = model_builder.build_model()
        
        # Unfreeze top 120 layers for better learning
        print("\n🔓 Unfreezing top layers...")
        base_model = None
        for layer in model.layers:
            if 'efficientnet' in layer.name.lower():
                base_model = layer
                break
        
        if base_model:
            base_model.trainable = True
            total_layers = len(base_model.layers)
            freeze_until = max(0, total_layers - 120)
            
            for i, layer in enumerate(base_model.layers):
                layer.trainable = (i >= freeze_until)
            
            trainable_count = sum([1 for layer in base_model.layers if layer.trainable])
            print(f"✅ Total layers: {total_layers}")
            print(f"✅ Unfroze top {trainable_count} layers")
        
        # Compile with CORRECT learning rate from config
        print("\n⚙️  Compiling model...")
        lr = TRAINING_CONFIG['learning_rate']  # This is 0.001 from config
        print(f"✅ Using learning rate: {lr}")
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=lr),
            loss=keras.losses.CategoricalCrossentropy(label_smoothing=0.1),
            metrics=[
                keras.metrics.CategoricalAccuracy(name='accuracy'),
                keras.metrics.TopKCategoricalAccuracy(k=5, name='top_5_accuracy')
            ]
        )
        
        self.model = model
        return model
    
    def create_callbacks(self):
        """Create training callbacks"""
        print("\n" + "=" * 80)
        print("📋 SETTING UP CALLBACKS")
        print("=" * 80)
        
        callbacks = []
        
        # Model checkpoint - save best model
        checkpoint = ModelCheckpoint(
            filepath=str(CHECKPOINTS_DIR / "virasat_best_model.h5"),
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        )
        callbacks.append(checkpoint)
        print("✅ ModelCheckpoint: Save best model based on val_accuracy")
        
        # Early stopping - with MORE patience (20 epochs)
        early_stop = EarlyStopping(
            monitor='val_loss',
            patience=20,  # Increased from 15
            restore_best_weights=True,
            verbose=1
        )
        callbacks.append(early_stop)
        print("✅ EarlyStopping: patience=20 epochs")
        
        # Reduce learning rate on plateau
        reduce_lr = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=7,
            min_lr=1e-7,
            verbose=1
        )
        callbacks.append(reduce_lr)
        print("✅ ReduceLROnPlateau: factor=0.5, patience=7")
        
        # CSV logger
        csv_logger = CSVLogger(str(LOGS_DIR / "training_history.csv"))
        callbacks.append(csv_logger)
        print(f"✅ CSVLogger: {LOGS_DIR / 'training_history.csv'}")
        
        return callbacks
    
    def train(self, class_weights):
        """Train the model"""
        print("\n" + "=" * 80)
        print("🏋️  STARTING TRAINING")
        print("=" * 80)
        print(f"Epochs: {TRAINING_CONFIG['epochs']}")
        print(f"Batch size: {TRAINING_CONFIG['batch_size']}")
        print(f"Learning rate: {TRAINING_CONFIG['learning_rate']}")
        print(f"Steps per epoch: {len(self.train_generator)}")
        print(f"Validation steps: {len(self.val_generator)}")
        print("=" * 80)
        
        callbacks = self.create_callbacks()
        
        history = self.model.fit(
            self.train_generator,
            epochs=TRAINING_CONFIG['epochs'],
            validation_data=self.val_generator,
            class_weight=class_weights,
            callbacks=callbacks,
            verbose=1
        )
        
        self.history = history
        return history
    
    def plot_training_history(self):
        """Plot training history"""
        print("\n" + "=" * 80)
        print("📊 PLOTTING TRAINING HISTORY")
        print("=" * 80)
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Accuracy
        axes[0, 0].plot(self.history.history['accuracy'], label='Train')
        axes[0, 0].plot(self.history.history['val_accuracy'], label='Validation')
        axes[0, 0].set_title('Model Accuracy')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Accuracy')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        # Loss
        axes[0, 1].plot(self.history.history['loss'], label='Train')
        axes[0, 1].plot(self.history.history['val_loss'], label='Validation')
        axes[0, 1].set_title('Model Loss')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Loss')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # Top-5 Accuracy
        axes[1, 0].plot(self.history.history['top_5_accuracy'], label='Train')
        axes[1, 0].plot(self.history.history['val_top_5_accuracy'], label='Validation')
        axes[1, 0].set_title('Top-5 Accuracy')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Top-5 Accuracy')
        axes[1, 0].legend()
        axes[1, 0].grid(True)
        
        # Learning Rate
        if 'lr' in self.history.history:
            axes[1, 1].plot(self.history.history['lr'])
            axes[1, 1].set_title('Learning Rate')
            axes[1, 1].set_xlabel('Epoch')
            axes[1, 1].set_ylabel('Learning Rate')
            axes[1, 1].set_yscale('log')
            axes[1, 1].grid(True)
        
        plt.tight_layout()
        plot_path = LOGS_DIR / "training_history.png"
        plt.savefig(str(plot_path), dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Training history plot saved: {plot_path}")
    
    def evaluate_model(self):
        """Evaluate model on test set"""
        print("\n" + "=" * 80)
        print("🎯 EVALUATING MODEL ON TEST SET")
        print("=" * 80)
        
        results = self.model.evaluate(self.test_generator, verbose=1)
        metric_names = self.model.metrics_names
        
        print("\n📊 Test Results:")
        for name, value in zip(metric_names, results):
            print(f"   {name}: {value:.4f}")
        
        results_dict = {name: float(value) for name, value in zip(metric_names, results)}
        
        with open(LOGS_DIR / "test_results.json", 'w') as f:
            json.dump(results_dict, f, indent=2)
        
        print(f"✅ Test results saved: {LOGS_DIR / 'test_results.json'}")
        
        return results_dict
    
    def save_final_model(self):
        """Save final model"""
        print("\n" + "=" * 80)
        print("💾 SAVING FINAL MODEL")
        print("=" * 80)
        
        # Save full model
        model_path = MODELS_DIR / "virasat_efficientnet_b3_final.h5"
        self.model.save(str(model_path))
        print(f"✅ Full model saved: {model_path}")
        
        # Save weights
        weights_path = MODELS_DIR / "virasat_weights_final.weights.h5"
        self.model.save_weights(str(weights_path))
        print(f"✅ Weights saved: {weights_path}")
        
        return model_path
    
    def run(self):
        """Run complete training pipeline"""
        try:
            start_time = time.time()
            
            # Setup
            self.setup_gpu()
            train_split, val_split, test_split = self.load_data_splits()
            train_gen, val_gen, test_gen = self.create_data_generators(train_split, val_split, test_split)
            class_weights = self.load_class_weights()
            
            # Build and prepare model
            model = self.build_and_prepare_model()
            
            # Train
            history = self.train(class_weights)
            
            # Plot history
            self.plot_training_history()
            
            # Evaluate
            test_results = self.evaluate_model()
            
            # Save
            model_path = self.save_final_model()
            
            training_time = time.time() - start_time
            
            print("\n" + "=" * 80)
            print("✅ TRAINING COMPLETE")
            print("=" * 80)
            print(f"⏱️  Training time: {training_time/3600:.2f} hours")
            print(f"📊 Final training accuracy: {history.history['accuracy'][-1]:.4f}")
            print(f"📊 Final validation accuracy: {history.history['val_accuracy'][-1]:.4f}")
            print(f"📊 Test accuracy: {test_results['accuracy']:.4f}")
            print(f"📊 Test top-5 accuracy: {test_results['top_5_accuracy']:.4f}")
            print("=" * 80)
            
            return model, history, test_results
            
        except Exception as e:
            print("\n" + "=" * 80)
            print("❌ TRAINING FAILED")
            print("=" * 80)
            print(f"Error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise


def main():
    """Main execution"""
    print("\n" + "=" * 80)
    print("विरासत (Virasat) - Fixed Model Training")
    print("=" * 80)
    
    trainer = VirasatTrainerFixed()
    model, history, test_results = trainer.run()
    
    print("\n🎉 ALL DONE!")
    
    return model, history, test_results


if __name__ == "__main__":
    model, history, test_results = main()
