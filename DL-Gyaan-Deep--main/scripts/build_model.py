"""
============================================================================
विरासत (Virasat) - Model Architecture
============================================================================
Build EfficientNetB3 model with transfer learning for monument classification
"""

import os
import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import config
import config
MODEL_CONFIG = config.MODEL_CONFIG
TRAINING_CONFIG = config.TRAINING_CONFIG
LOGS_DIR = config.LOGS_DIR
MODELS_DIR = config.MODELS_DIR

# TensorFlow imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Suppress TF warnings
os.environ['TF_USE_LEGACY_KERAS'] = '1'  # Use legacy Keras for compatibility
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.applications import EfficientNetB3
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.losses import CategoricalCrossentropy
from tensorflow.keras.metrics import CategoricalAccuracy, TopKCategoricalAccuracy


class VirasatModel:
    """Build and configure the Virasat monument classification model"""
    
    def __init__(self, input_size=300, num_classes=145, weights='imagenet'):
        self.input_size = input_size
        self.num_classes = num_classes
        self.weights = weights
        self.model = None
        
        print("=" * 80)
        print("🏗️  INITIALIZING VIRASAT MODEL")
        print("=" * 80)
        print(f"Input Size: {input_size}×{input_size}")
        print(f"Number of Classes: {num_classes}")
        print(f"Pre-trained Weights: {weights}")
    
    def build_model(self):
        """Build EfficientNetB3 model with custom head"""
        print("\n" + "=" * 80)
        print("🔨 BUILDING MODEL ARCHITECTURE")
        print("=" * 80)
        
        # Load pre-trained EfficientNetB3 backbone
        print("\n📥 Loading EfficientNetB3 backbone (pre-trained on ImageNet)...")
        base_model = EfficientNetB3(
            include_top=False,
            weights=self.weights,
            input_shape=(self.input_size, self.input_size, 3),
            pooling='avg'
        )
        
        # Input layer
        inputs = base_model.input
        
        # Freeze base model layers initially
        base_model.trainable = False
        print(f"✅ Backbone loaded: {len(base_model.layers)} layers (frozen)")
        
        # Get features from base model
        x = base_model.output
        
        # Custom classification head
        print("\n🎯 Adding custom classification head...")
        
        # Dense layer 1
        x = layers.Dense(512, activation='relu', name='dense_1')(x)
        x = layers.BatchNormalization(name='bn_1')(x)
        x = layers.Dropout(0.5, name='dropout_1')(x)
        
        # Dense layer 2
        x = layers.Dense(256, activation='relu', name='dense_2')(x)
        x = layers.BatchNormalization(name='bn_2')(x)
        x = layers.Dropout(0.3, name='dropout_2')(x)
        
        # Output layer
        outputs = layers.Dense(self.num_classes, activation='softmax', name='predictions')(x)
        
        # Create model
        self.model = models.Model(inputs=inputs, outputs=outputs, name='Virasat_EfficientNetB3')
        
        print("✅ Custom head added:")
        print("   - Dense(512) + BatchNorm + Dropout(0.5)")
        print("   - Dense(256) + BatchNorm + Dropout(0.3)")
        print("   - Dense(145, softmax)")
        
        return self.model
    
    def compile_model(self, learning_rate=0.0001):
        """Compile model with optimizer, loss, and metrics"""
        print("\n" + "=" * 80)
        print("⚙️  COMPILING MODEL")
        print("=" * 80)
        
        if self.model is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        # Optimizer
        optimizer = Adam(learning_rate=learning_rate)
        
        # Loss function
        loss = CategoricalCrossentropy(label_smoothing=0.1)
        
        # Metrics
        metrics = [
            CategoricalAccuracy(name='accuracy'),
            TopKCategoricalAccuracy(k=5, name='top_5_accuracy')
        ]
        
        # Compile
        self.model.compile(
            optimizer=optimizer,
            loss=loss,
            metrics=metrics
        )
        
        print(f"✅ Optimizer: Adam (lr={learning_rate})")
        print(f"✅ Loss: Categorical Crossentropy (label_smoothing=0.1)")
        print(f"✅ Metrics: Accuracy, Top-5 Accuracy")
        
        return self.model
    
    def unfreeze_base_model(self, num_layers_to_unfreeze=50):
        """Unfreeze top layers of base model for fine-tuning"""
        print("\n" + "=" * 80)
        print("🔓 UNFREEZING BASE MODEL LAYERS FOR FINE-TUNING")
        print("=" * 80)
        
        if self.model is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        # Get base model (it's the second layer in our model)
        base_model = None
        for layer in self.model.layers:
            if 'efficientnet' in layer.name.lower():
                base_model = layer
                break
        
        if base_model is None:
            print("⚠️  Could not find EfficientNet base model")
            return self.model
        
        # Unfreeze the base model
        base_model.trainable = True
        
        # Freeze all layers except the last num_layers_to_unfreeze
        total_layers = len(base_model.layers)
        freeze_until = max(0, total_layers - num_layers_to_unfreeze)
        
        for i, layer in enumerate(base_model.layers):
            if i < freeze_until:
                layer.trainable = False
            else:
                layer.trainable = True
        
        trainable_count = sum([1 for layer in base_model.layers if layer.trainable])
        
        print(f"✅ Total layers in base model: {total_layers}")
        print(f"✅ Frozen layers: {freeze_until}")
        print(f"✅ Trainable layers: {trainable_count}")
        print(f"✅ Unfroze top {num_layers_to_unfreeze} layers for fine-tuning")
        
        return self.model
    
    def get_model_summary(self):
        """Get model summary"""
        if self.model is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        print("\n" + "=" * 80)
        print("📋 MODEL SUMMARY")
        print("=" * 80)
        
        self.model.summary()
        
        # Count parameters
        total_params = self.model.count_params()
        trainable_params = sum([tf.size(w).numpy() for w in self.model.trainable_weights])
        non_trainable_params = total_params - trainable_params
        
        print("\n📊 Parameter Count:")
        print(f"   Total: {total_params:,}")
        print(f"   Trainable: {trainable_params:,}")
        print(f"   Non-trainable: {non_trainable_params:,}")
        
        return {
            'total_params': int(total_params),
            'trainable_params': int(trainable_params),
            'non_trainable_params': int(non_trainable_params)
        }
    
    def save_model_architecture(self, filepath=None):
        """Save model architecture to file"""
        if filepath is None:
            filepath = LOGS_DIR / "model_architecture.txt"
        
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            self.model.summary(print_fn=lambda x: f.write(x + '\n'))
        
        print(f"\n✅ Model architecture saved: {filepath}")
        
        return filepath
    
    def plot_model_architecture(self, filepath=None):
        """Plot model architecture diagram"""
        if filepath is None:
            filepath = LOGS_DIR / "model_architecture.png"
        
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            keras.utils.plot_model(
                self.model,
                to_file=str(filepath),
                show_shapes=True,
                show_layer_names=True,
                rankdir='TB',
                expand_nested=False,
                dpi=96
            )
            print(f"✅ Model diagram saved: {filepath}")
        except Exception as e:
            print(f"⚠️  Could not plot model: {e}")
        
        return filepath


def main():
    """Main execution"""
    # Set UTF-8 encoding for Windows console
    import sys
    if sys.platform == 'win32':
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    
    print("\n" + "=" * 80)
    print("Virasat - Model Architecture")
    print("Indian Heritage Monument Recognition System")
    print("=" * 80)
    
    # Initialize model builder
    model_builder = VirasatModel(
        input_size=MODEL_CONFIG['input_size'],
        num_classes=MODEL_CONFIG['num_classes'],
        weights=MODEL_CONFIG['weights']
    )
    
    # Build model
    model = model_builder.build_model()
    
    # Compile model
    model = model_builder.compile_model(
        learning_rate=TRAINING_CONFIG['learning_rate']
    )
    
    # Get summary
    params = model_builder.get_model_summary()
    
    # Save architecture
    model_builder.save_model_architecture()
    
    # Plot architecture (optional)
    try:
        model_builder.plot_model_architecture()
    except:
        print("⚠️  Skipping model diagram (graphviz not installed)")
    
    # Save model config
    config_path = LOGS_DIR / "model_config.json"
    with open(config_path, 'w') as f:
        json.dump({
            'input_size': MODEL_CONFIG['input_size'],
            'num_classes': MODEL_CONFIG['num_classes'],
            'weights': MODEL_CONFIG['weights'],
            'learning_rate': TRAINING_CONFIG['learning_rate'],
            'parameters': params
        }, f, indent=2)
    
    print(f"\n✅ Model config saved: {config_path}")
    
    print("\n" + "=" * 80)
    print("✅ MODEL ARCHITECTURE COMPLETE")
    print("=" * 80)
    print(f"\n📊 Model Statistics:")
    print(f"   Input: {MODEL_CONFIG['input_size']}×{MODEL_CONFIG['input_size']}×3")
    print(f"   Output: {MODEL_CONFIG['num_classes']} classes")
    print(f"   Total Parameters: {params['total_params']:,}")
    print(f"   Trainable Parameters: {params['trainable_params']:,}")
    
    print("\n🎉 Model ready for training!")
    print("=" * 80)
    
    return model


if __name__ == "__main__":
    model = main()
