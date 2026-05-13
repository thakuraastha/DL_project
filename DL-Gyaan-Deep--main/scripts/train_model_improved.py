"""
============================================================================
विरासत (Virasat) - Improved Model Training with Fine-Tuning
============================================================================
Two-stage training: 
1. Train custom head with frozen backbone
2. Fine-tune with unfrozen top layers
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


class ImprovedVirasatTrainer:
    """Improved trainer with two-stage training"""
    
    def __init__(self):
        self.model = None
        self.history_stage1 = None
        self.history_stage2 = None
        self.train_generator = None
        self.val_generator = None
        self.test_generator = None
        
        # Set UTF-8 encoding for Windows
        if sys.platform == 'win32':
            import codecs
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
            sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
        
        print("=" * 80)
        print("🚀 VIRASAT IMPROVED MODEL TRAINING (TWO-STAGE)")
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
    
    def train_stage1(self, model, train_gen, val_gen, class_weights):
        """Stage 1: Train custom head with frozen backbone"""
        print("\n" + "=" * 80)
        print("🎯 STAGE 1: TRAINING CUSTOM HEAD (Frozen Backbone)")
        print("=" * 80)
        print(f"Epochs: 15")
        print(f"Learning rate: {TRAINING_CONFIG['learning_rate']}")
        
        # Callbacks for stage 1
        checkpoint = ModelCheckpoint(
            filepath=str(CHECKPOINTS_DIR / "stage1_best.h5"),
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        )
        
        csv_logger = CSVLogger(str(LOGS_DIR / "stage1_history.csv"))
        
        # Train for 15 epochs
        history = model.fit(
            train_gen,
            epochs=15,
            validation_data=val_gen,
            class_weight=class_weights,
            callbacks=[checkpoint, csv_logger],
            verbose=1
        )
        
        print(f"\n✅ Stage 1 Complete!")
        print(f"📊 Best val accuracy: {max(history.history['val_accuracy']):.4f}")
        
        return history
    
    def train_stage2(self, model, train_gen, val_gen, class_weights):
        """Stage 2: Fine-tune with unfrozen layers"""
        print("\n" + "=" * 80)
        print("🔥 STAGE 2: FINE-TUNING (Unfrozen Top Layers)")
        print("=" * 80)
        
        # Unfreeze top 100 layers
        base_model = None
        for layer in model.layers:
            if 'efficientnet' in layer.name.lower():
                base_model = layer
                break
        
        if base_model:
            base_model.trainable = True
            total_layers = len(base_model.layers)
            freeze_until = max(0, total_layers - 100)
            
            for i, layer in enumerate(base_model.layers):
                layer.trainable = (i >= freeze_until)
            
            trainable_count = sum([1 for layer in base_model.layers if layer.trainable])
            print(f"✅ Unfroze {trainable_count} layers")
        
        # Recompile with lower learning rate
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=TRAINING_CONFIG['learning_rate'] / 10),
            loss=keras.losses.CategoricalCrossentropy(label_smoothing=0.1),
            metrics=[
                keras.metrics.CategoricalAccuracy(name='accuracy'),
                keras.metrics.TopKCategoricalAccuracy(k=5, name='top_5_accuracy')
            ]
        )
        
        print(f"✅ Recompiled with learning rate: {TRAINING_CONFIG['learning_rate'] / 10}")
        
        # Callbacks for stage 2
        checkpoint = ModelCheckpoint(
            filepath=str(CHECKPOINTS_DIR / "virasat_best_model.h5"),
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        )
        
        early_stop = EarlyStopping(
            monitor='val_loss',
            patience=TRAINING_CONFIG['early_stopping_patience'],
            restore_best_weights=True,
            verbose=1
        )
        
        reduce_lr = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=TRAINING_CONFIG['reduce_lr_patience'],
            min_lr=1e-7,
            verbose=1
        )
        
        csv_logger = CSVLogger(str(LOGS_DIR / "stage2_history.csv"))
        
        # Train for remaining epochs
        history = model.fit(
            train_gen,
            epochs=35,
            validation_data=val_gen,
            class_weight=class_weights,
            callbacks=[checkpoint, early_stop, reduce_lr, csv_logger],
            verbose=1
        )
        
        print(f"\n✅ Stage 2 Complete!")
        print(f"📊 Best val accuracy: {max(history.history['val_accuracy']):.4f}")
        
        return history
    
    def evaluate_and_save(self, model):
        """Evaluate and save model"""
        print("\n" + "=" * 80)
        print("🎯 EVALUATING MODEL ON TEST SET")
        print("=" * 80)
        
        results = model.evaluate(self.test_generator, verbose=1)
        metric_names = model.metrics_names
        
        print("\n📊 Test Results:")
        for name, value in zip(metric_names, results):
            print(f"   {name}: {value:.4f}")
        
        results_dict = {name: float(value) for name, value in zip(metric_names, results)}
        
        with open(LOGS_DIR / "test_results.json", 'w') as f:
            json.dump(results_dict, f, indent=2)
        
        # Save model
        model_path = MODELS_DIR / "virasat_efficientnet_b3_final.h5"
        model.save(str(model_path))
        print(f"\n✅ Model saved: {model_path}")
        
        # Save weights
        weights_path = MODELS_DIR / "virasat_weights_final.weights.h5"
        model.save_weights(str(weights_path))
        print(f"✅ Weights saved: {weights_path}")
        
        return results_dict
    
    def run(self):
        """Run complete two-stage training"""
        try:
            start_time = time.time()
            
            # Setup
            self.setup_gpu()
            train_split, val_split, test_split = self.load_data_splits()
            train_gen, val_gen, test_gen = self.create_data_generators(train_split, val_split, test_split)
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
            model = model_builder.compile_model(learning_rate=TRAINING_CONFIG['learning_rate'])
            
            # Stage 1: Train head
            self.history_stage1 = self.train_stage1(model, train_gen, val_gen, class_weights)
            
            # Stage 2: Fine-tune
            self.history_stage2 = self.train_stage2(model, train_gen, val_gen, class_weights)
            
            # Evaluate and save
            test_results = self.evaluate_and_save(model)
            
            training_time = time.time() - start_time
            
            print("\n" + "=" * 80)
            print("🎉 TRAINING COMPLETE!")
            print("=" * 80)
            print(f"⏱️  Total time: {training_time/3600:.2f} hours")
            print(f"📊 Test accuracy: {test_results['accuracy']:.4f}")
            print(f"📊 Test top-5 accuracy: {test_results['top_5_accuracy']:.4f}")
            print("=" * 80)
            
            return model, test_results
            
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
    print("विरासत (Virasat) - Improved Model Training")
    print("=" * 80)
    
    trainer = ImprovedVirasatTrainer()
    model, test_results = trainer.run()
    
    print("\n🎉 ALL DONE!")
    
    return model, test_results


if __name__ == "__main__":
    model, test_results = main()
