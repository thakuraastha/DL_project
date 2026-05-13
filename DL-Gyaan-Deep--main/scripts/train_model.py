"""
============================================================================
विरासत (Virasat) - Model Training
============================================================================
Train EfficientNetB3 model for monument classification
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
    ModelCheckpoint, EarlyStopping, ReduceLROnPlateau,
    TensorBoard, CSVLogger
)

# Import model builder
from build_model import VirasatModel


class VirasatTrainer:
    """Train the Virasat monument classification model"""
    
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
        print("🚀 VIRASAT MODEL TRAINING")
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
                # Enable memory growth
                for gpu in gpus:
                    tf.config.experimental.set_memory_growth(gpu, True)
                
                print(f"✅ Found {len(gpus)} GPU(s):")
                for i, gpu in enumerate(gpus):
                    print(f"   GPU {i}: {gpu.name}")
                
                # Set memory limit if specified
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
        
        # Load splits
        train_split_path = LOGS_DIR / "train_split.json"
        val_split_path = LOGS_DIR / "val_split.json"
        test_split_path = LOGS_DIR / "test_split.json"
        
        with open(train_split_path, 'r') as f:
            train_split = json.load(f)
        
        with open(val_split_path, 'r') as f:
            val_split = json.load(f)
        
        with open(test_split_path, 'r') as f:
            test_split = json.load(f)
        
        print(f"✅ Train samples: {len(train_split)}")
        print(f"✅ Validation samples: {len(val_split)}")
        print(f"✅ Test samples: {len(test_split)}")
        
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
        
        # Validation and test data generators (no augmentation)
        val_test_datagen = ImageDataGenerator(rescale=1./255)
        
        # Create generators from dataframe
        import pandas as pd
        
        # Prepare dataframes - handle both formats
        if isinstance(train_split, dict) and 'paths' in train_split:
            # New format: {'paths': [...], 'labels': [...]}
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
        else:
            # Old format: list of dicts
            train_df = pd.DataFrame(train_split)
            val_df = pd.DataFrame(val_split)
            test_df = pd.DataFrame(test_split)
        
        # Add full path to dataset
        dataset_base = config.DATASET_PATH.parent  # Use parent since paths include 'clean\'
        train_df['path'] = train_df['path'].apply(lambda x: str(dataset_base / x))
        val_df['path'] = val_df['path'].apply(lambda x: str(dataset_base / x))
        test_df['path'] = test_df['path'].apply(lambda x: str(dataset_base / x))
        
        # Convert category to string
        train_df['category'] = train_df['category'].astype(str)
        val_df['category'] = val_df['category'].astype(str)
        test_df['category'] = test_df['category'].astype(str)
        
        # Create a list of all 145 category names in order
        all_category_names = [config.get_category_name(i) for i in range(MODEL_CONFIG['num_classes'])]
        
        # Training generator
        self.train_generator = train_datagen.flow_from_dataframe(
            dataframe=train_df,
            x_col='path',
            y_col='category',
            target_size=(MODEL_CONFIG['input_size'], MODEL_CONFIG['input_size']),
            batch_size=TRAINING_CONFIG['batch_size'],
            class_mode='categorical',
            classes=all_category_names,  # Use all 145 category names
            shuffle=True,
            seed=42
        )
        
        # Validation generator
        self.val_generator = val_test_datagen.flow_from_dataframe(
            dataframe=val_df,
            x_col='path',
            y_col='category',
            target_size=(MODEL_CONFIG['input_size'], MODEL_CONFIG['input_size']),
            batch_size=TRAINING_CONFIG['batch_size'],
            class_mode='categorical',
            classes=all_category_names,  # Use all 145 category names
            shuffle=False
        )
        
        # Test generator
        self.test_generator = val_test_datagen.flow_from_dataframe(
            dataframe=test_df,
            x_col='path',
            y_col='category',
            target_size=(MODEL_CONFIG['input_size'], MODEL_CONFIG['input_size']),
            batch_size=TRAINING_CONFIG['batch_size'],
            class_mode='categorical',
            classes=all_category_names,  # Use all 145 category names
            shuffle=False
        )
        
        print(f"✅ Training generator: {len(self.train_generator)} batches")
        print(f"✅ Validation generator: {len(self.val_generator)} batches")
        print(f"✅ Test generator: {len(self.test_generator)} batches")
        print(f"✅ Batch size: {TRAINING_CONFIG['batch_size']}")
        
        return self.train_generator, self.val_generator, self.test_generator
    
    def load_class_weights(self):
        """Load class weights for imbalanced dataset"""
        print("\n" + "=" * 80)
        print("⚖️  LOADING CLASS WEIGHTS")
        print("=" * 80)
        
        weights_path = LOGS_DIR / "class_weights.json"
        
        if weights_path.exists():
            with open(weights_path, 'r') as f:
                class_weights = json.load(f)
            
            # Convert string keys to integers
            class_weights = {int(k): v for k, v in class_weights.items()}
            
            print(f"✅ Loaded class weights for {len(class_weights)} classes")
            print(f"   Min weight: {min(class_weights.values()):.4f}")
            print(f"   Max weight: {max(class_weights.values()):.4f}")
            
            return class_weights
        else:
            print("⚠️  No class weights found. Training without weights.")
            return None
    
    def create_callbacks(self):
        """Create training callbacks"""
        print("\n" + "=" * 80)
        print("📞 CREATING CALLBACKS")
        print("=" * 80)
        
        callbacks = []
        
        # Model checkpoint - save best model
        checkpoint_path = CHECKPOINTS_DIR / "virasat_best_model.h5"
        checkpoint = ModelCheckpoint(
            filepath=str(checkpoint_path),
            monitor='val_accuracy',
            save_best_only=True,
            save_weights_only=False,
            mode='max',
            verbose=1
        )
        callbacks.append(checkpoint)
        print(f"✅ ModelCheckpoint: {checkpoint_path}")
        
        # Early stopping
        early_stop = EarlyStopping(
            monitor='val_loss',
            patience=TRAINING_CONFIG['early_stopping_patience'],
            restore_best_weights=True,
            verbose=1
        )
        callbacks.append(early_stop)
        print(f"✅ EarlyStopping: patience={TRAINING_CONFIG['early_stopping_patience']}")
        
        # Reduce learning rate on plateau
        reduce_lr = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=TRAINING_CONFIG['reduce_lr_patience'],
            min_lr=1e-7,
            verbose=1
        )
        callbacks.append(reduce_lr)
        print(f"✅ ReduceLROnPlateau: patience={TRAINING_CONFIG['reduce_lr_patience']}")
        
        # TensorBoard
        tensorboard_dir = LOGS_DIR / "tensorboard" / datetime.now().strftime("%Y%m%d-%H%M%S")
        tensorboard = TensorBoard(
            log_dir=str(tensorboard_dir),
            histogram_freq=1,
            write_graph=True,
            write_images=False
        )
        callbacks.append(tensorboard)
        print(f"✅ TensorBoard: {tensorboard_dir}")
        
        # CSV Logger
        csv_path = LOGS_DIR / "training_history.csv"
        csv_logger = CSVLogger(str(csv_path), append=False)
        callbacks.append(csv_logger)
        print(f"✅ CSVLogger: {csv_path}")
        
        return callbacks
    
    def train(self, model, train_gen, val_gen, class_weights, callbacks):
        """Train the model"""
        print("\n" + "=" * 80)
        print("🏋️  STARTING TRAINING")
        print("=" * 80)
        print(f"Epochs: {TRAINING_CONFIG['epochs']}")
        print(f"Batch size: {TRAINING_CONFIG['batch_size']}")
        print(f"Learning rate: {TRAINING_CONFIG['learning_rate']}")
        print(f"Steps per epoch: {len(train_gen)}")
        print(f"Validation steps: {len(val_gen)}")
        print("=" * 80)
        
        start_time = time.time()
        
        # Train model
        history = model.fit(
            train_gen,
            epochs=TRAINING_CONFIG['epochs'],
            validation_data=val_gen,
            class_weight=class_weights,
            callbacks=callbacks,
            verbose=1
        )
        
        training_time = time.time() - start_time
        
        print("\n" + "=" * 80)
        print("✅ TRAINING COMPLETE")
        print("=" * 80)
        print(f"⏱️  Training time: {training_time/3600:.2f} hours")
        print(f"📊 Final training accuracy: {history.history['accuracy'][-1]:.4f}")
        print(f"📊 Final validation accuracy: {history.history['val_accuracy'][-1]:.4f}")
        
        return history
    
    def plot_training_history(self, history):
        """Plot training history"""
        print("\n" + "=" * 80)
        print("📊 PLOTTING TRAINING HISTORY")
        print("=" * 80)
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Accuracy
        axes[0, 0].plot(history.history['accuracy'], label='Train Accuracy')
        axes[0, 0].plot(history.history['val_accuracy'], label='Val Accuracy')
        axes[0, 0].set_title('Model Accuracy', fontsize=14, fontweight='bold')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Accuracy')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # Loss
        axes[0, 1].plot(history.history['loss'], label='Train Loss')
        axes[0, 1].plot(history.history['val_loss'], label='Val Loss')
        axes[0, 1].set_title('Model Loss', fontsize=14, fontweight='bold')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Loss')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        # Top-5 Accuracy
        axes[1, 0].plot(history.history['top_5_accuracy'], label='Train Top-5 Acc')
        axes[1, 0].plot(history.history['val_top_5_accuracy'], label='Val Top-5 Acc')
        axes[1, 0].set_title('Top-5 Accuracy', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Top-5 Accuracy')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        # Learning rate (if available)
        if 'lr' in history.history:
            axes[1, 1].plot(history.history['lr'], label='Learning Rate', color='orange')
            axes[1, 1].set_title('Learning Rate', fontsize=14, fontweight='bold')
            axes[1, 1].set_xlabel('Epoch')
            axes[1, 1].set_ylabel('Learning Rate')
            axes[1, 1].set_yscale('log')
            axes[1, 1].legend()
            axes[1, 1].grid(True, alpha=0.3)
        else:
            axes[1, 1].text(0.5, 0.5, 'Learning Rate\nNot Tracked', 
                           ha='center', va='center', fontsize=12)
            axes[1, 1].axis('off')
        
        plt.tight_layout()
        
        # Save plot
        plot_path = LOGS_DIR / "training_history.png"
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        print(f"✅ Training history plot saved: {plot_path}")
        
        plt.close()
    
    def evaluate_model(self, model, test_gen):
        """Evaluate model on test set"""
        print("\n" + "=" * 80)
        print("🎯 EVALUATING MODEL ON TEST SET")
        print("=" * 80)
        
        # Evaluate
        results = model.evaluate(test_gen, verbose=1)
        
        # Get metric names
        metric_names = model.metrics_names
        
        print("\n📊 Test Results:")
        for name, value in zip(metric_names, results):
            print(f"   {name}: {value:.4f}")
        
        # Save results
        results_dict = {name: float(value) for name, value in zip(metric_names, results)}
        results_path = LOGS_DIR / "test_results.json"
        
        with open(results_path, 'w') as f:
            json.dump(results_dict, f, indent=2)
        
        print(f"\n✅ Test results saved: {results_path}")
        
        return results_dict
    
    def save_final_model(self, model):
        """Save final trained model"""
        print("\n" + "=" * 80)
        print("💾 SAVING FINAL MODEL")
        print("=" * 80)
        
        # Save full model
        model_path = MODELS_DIR / "virasat_efficientnet_b3_final.h5"
        model.save(str(model_path))
        print(f"✅ Full model saved: {model_path}")
        
        # Save weights only (with correct extension for Keras 3.x)
        weights_path = MODELS_DIR / "virasat_weights_final.weights.h5"
        model.save_weights(str(weights_path))
        print(f"✅ Weights saved: {weights_path}")
        
        # Save model config
        config_path = MODELS_DIR / "model_config.json"
        with open(config_path, 'w') as f:
            json.dump({
                'input_size': MODEL_CONFIG['input_size'],
                'num_classes': MODEL_CONFIG['num_classes'],
                'architecture': 'EfficientNetB3',
                'training_config': TRAINING_CONFIG,
                'timestamp': datetime.now().isoformat()
            }, f, indent=2)
        print(f"✅ Model config saved: {config_path}")
        
        return model_path
    
    def run(self):
        """Run complete training pipeline"""
        try:
            # Setup GPU
            self.setup_gpu()
            
            # Load data splits
            train_split, val_split, test_split = self.load_data_splits()
            
            # Create data generators
            train_gen, val_gen, test_gen = self.create_data_generators(
                train_split, val_split, test_split
            )
            
            # Load class weights
            class_weights = self.load_class_weights()
            
            # Build model
            print("\n" + "=" * 80)
            print("🏗️  BUILDING MODEL")
            print("=" * 80)
            
            model_builder = VirasatModel(
                input_size=MODEL_CONFIG['input_size'],
                num_classes=MODEL_CONFIG['num_classes'],
                weights=MODEL_CONFIG['weights']
            )
            
            model = model_builder.build_model()
            model = model_builder.compile_model(
                learning_rate=TRAINING_CONFIG['learning_rate']
            )
            
            # Create callbacks
            callbacks = self.create_callbacks()
            
            # Train model
            history = self.train(model, train_gen, val_gen, class_weights, callbacks)
            
            # Plot training history
            self.plot_training_history(history)
            
            # Evaluate on test set
            test_results = self.evaluate_model(model, test_gen)
            
            # Save final model
            model_path = self.save_final_model(model)
            
            print("\n" + "=" * 80)
            print("🎉 TRAINING PIPELINE COMPLETE!")
            print("=" * 80)
            print(f"✅ Model saved: {model_path}")
            print(f"✅ Test accuracy: {test_results['accuracy']:.4f}")
            print(f"✅ Test top-5 accuracy: {test_results['top_5_accuracy']:.4f}")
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
    print("विरासत (Virasat) - Model Training")
    print("Indian Heritage Monument Recognition System")
    print("=" * 80)
    
    # Create trainer
    trainer = VirasatTrainer()
    
    # Run training
    model, history, test_results = trainer.run()
    
    print("\n" + "=" * 80)
    print("✅ ALL DONE! MODEL READY FOR DEPLOYMENT")
    print("=" * 80)
    
    return model, history, test_results


if __name__ == "__main__":
    model, history, test_results = main()
