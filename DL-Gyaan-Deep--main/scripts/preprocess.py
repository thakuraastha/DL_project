"""
============================================================================
विरासत (Virasat) - Data Preprocessing & Augmentation
============================================================================
Data preprocessing, augmentation, and generator creation for training
"""

import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import json
import cv2
from PIL import Image
import matplotlib.pyplot as plt
import seaborn as sns

# TensorFlow imports
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.utils import to_categorical

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import from our config module
import config
DATASET_PATH = config.DATASET_PATH
MODEL_CONFIG = config.MODEL_CONFIG
TRAINING_CONFIG = config.TRAINING_CONFIG
AUGMENTATION_CONFIG = config.AUGMENTATION_CONFIG
MONUMENT_CATEGORIES = config.MONUMENT_CATEGORIES
LOGS_DIR = config.LOGS_DIR


class DataPreprocessor:
    """Preprocess and augment heritage monument images"""
    
    def __init__(self, input_size=300, num_classes=145):
        self.input_size = input_size
        self.num_classes = num_classes
        
        # Load splits
        self.train_data = self.load_split('train')
        self.val_data = self.load_split('val')
        self.test_data = self.load_split('test')
        
        print(f"✅ Loaded splits:")
        print(f"   Train: {len(self.train_data['paths']):,} images")
        print(f"   Val:   {len(self.val_data['paths']):,} images")
        print(f"   Test:  {len(self.test_data['paths']):,} images")
    
    def load_split(self, split_name):
        """Load split from JSON file"""
        split_path = LOGS_DIR / f"{split_name}_split.json"
        
        if not split_path.exists():
            raise FileNotFoundError(f"Split file not found: {split_path}")
        
        with open(split_path, 'r') as f:
            data = json.load(f)
        
        return data
    
    def create_data_generators(self):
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
        
        # Validation and test generators (no augmentation, only rescaling)
        val_test_datagen = ImageDataGenerator(rescale=1./255)
        
        print("✅ Training generator: WITH augmentation")
        print("✅ Validation generator: NO augmentation (rescale only)")
        print("✅ Test generator: NO augmentation (rescale only)")
        
        return train_datagen, val_test_datagen, val_test_datagen
    
    def preprocess_image(self, image_path, target_size=None):
        """Preprocess a single image"""
        if target_size is None:
            target_size = (self.input_size, self.input_size)
        
        # Read image
        img = cv2.imread(str(image_path))
        
        if img is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        # Convert BGR to RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Resize
        img = cv2.resize(img, target_size, interpolation=cv2.INTER_AREA)
        
        # Normalize to [0, 1]
        img = img.astype(np.float32) / 255.0
        
        return img
    
    def visualize_augmentation(self, num_samples=5, save_path=None):
        """Visualize augmentation effects"""
        print("\n" + "=" * 80)
        print("📊 VISUALIZING AUGMENTATION")
        print("=" * 80)
        
        # Get random training images
        np.random.seed(42)
        sample_indices = np.random.choice(len(self.train_data['paths']), num_samples, replace=False)
        
        # Create augmentation generator
        datagen = ImageDataGenerator(
            rotation_range=AUGMENTATION_CONFIG['rotation_range'],
            width_shift_range=AUGMENTATION_CONFIG['width_shift_range'],
            height_shift_range=AUGMENTATION_CONFIG['height_shift_range'],
            shear_range=AUGMENTATION_CONFIG['shear_range'],
            zoom_range=AUGMENTATION_CONFIG['zoom_range'],
            horizontal_flip=AUGMENTATION_CONFIG['horizontal_flip'],
            brightness_range=AUGMENTATION_CONFIG['brightness_range'],
            fill_mode=AUGMENTATION_CONFIG['fill_mode']
        )
        
        # Create figure
        fig, axes = plt.subplots(num_samples, 5, figsize=(20, 4*num_samples))
        fig.suptitle('Data Augmentation Examples', fontsize=16, fontweight='bold')
        
        for i, idx in enumerate(sample_indices):
            # Get image path
            img_path = Path(self.train_data['paths'][idx])
            full_path = DATASET_PATH.parent / img_path
            
            # Load original image
            img = self.preprocess_image(full_path)
            
            # Show original
            axes[i, 0].imshow(img)
            axes[i, 0].set_title('Original', fontsize=10)
            axes[i, 0].axis('off')
            
            # Generate 4 augmented versions
            img_expanded = np.expand_dims(img, axis=0)
            
            aug_iter = datagen.flow(img_expanded, batch_size=1)
            
            for j in range(1, 5):
                aug_img = next(aug_iter)[0]
                axes[i, j].imshow(aug_img)
                axes[i, j].set_title(f'Augmented {j}', fontsize=10)
                axes[i, j].axis('off')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Augmentation visualization saved: {save_path}")
        
        plt.close()
        
        return fig
    
    def visualize_sample_images(self, num_samples=20, save_path=None):
        """Visualize sample images from dataset"""
        print("\n" + "=" * 80)
        print("📊 VISUALIZING SAMPLE IMAGES")
        print("=" * 80)
        
        # Get random training images from different categories
        category_samples = {}
        for path, label in zip(self.train_data['paths'], self.train_data['labels']):
            if label not in category_samples:
                category_samples[label] = []
            category_samples[label].append(path)
        
        # Select one image from each of the first num_samples categories
        selected_categories = list(category_samples.keys())[:num_samples]
        
        # Create figure
        rows = 4
        cols = 5
        fig, axes = plt.subplots(rows, cols, figsize=(20, 16))
        fig.suptitle('Sample Images from Dataset', fontsize=16, fontweight='bold')
        
        for i, category in enumerate(selected_categories):
            if i >= rows * cols:
                break
            
            row = i // cols
            col = i % cols
            
            # Get first image from this category
            img_path = Path(category_samples[category][0])
            full_path = DATASET_PATH.parent / img_path
            
            # Load and display image
            try:
                img = self.preprocess_image(full_path)
                axes[row, col].imshow(img)
                axes[row, col].set_title(category[:30], fontsize=8)
                axes[row, col].axis('off')
            except Exception as e:
                print(f"⚠️  Could not load image: {img_path} - {e}")
                axes[row, col].axis('off')
        
        # Hide unused subplots
        for i in range(len(selected_categories), rows * cols):
            row = i // cols
            col = i % cols
            axes[row, col].axis('off')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Sample images visualization saved: {save_path}")
        
        plt.close()
        
        return fig
    
    def get_class_weights(self):
        """Calculate class weights for handling imbalance"""
        print("\n" + "=" * 80)
        print("⚖️  CALCULATING CLASS WEIGHTS")
        print("=" * 80)
        
        # Count samples per class in training set
        from collections import Counter
        label_counts = Counter(self.train_data['labels'])
        
        # Calculate weights (inverse frequency)
        total_samples = len(self.train_data['labels'])
        num_classes = len(label_counts)
        
        class_weights = {}
        for category, count in label_counts.items():
            # Get category index
            if category in MONUMENT_CATEGORIES:
                idx = MONUMENT_CATEGORIES.index(category)
                weight = total_samples / (num_classes * count)
                class_weights[idx] = weight
        
        print(f"✅ Calculated weights for {len(class_weights)} classes")
        print(f"   Min weight: {min(class_weights.values()):.4f}")
        print(f"   Max weight: {max(class_weights.values()):.4f}")
        print(f"   Mean weight: {np.mean(list(class_weights.values())):.4f}")
        
        return class_weights
    
    def run_full_preprocessing(self):
        """Run complete preprocessing pipeline"""
        print("\n" + "=" * 80)
        print("🚀 STARTING DATA PREPROCESSING")
        print("=" * 80)
        
        # Step 1: Create data generators
        train_gen, val_gen, test_gen = self.create_data_generators()
        
        # Step 2: Calculate class weights
        class_weights = self.get_class_weights()
        
        # Step 3: Visualize sample images
        sample_viz_path = LOGS_DIR / "sample_images.png"
        self.visualize_sample_images(num_samples=20, save_path=sample_viz_path)
        
        # Step 4: Visualize augmentation
        aug_viz_path = LOGS_DIR / "augmentation_examples.png"
        self.visualize_augmentation(num_samples=5, save_path=aug_viz_path)
        
        # Step 5: Save class weights
        weights_path = LOGS_DIR / "class_weights.json"
        with open(weights_path, 'w') as f:
            json.dump(class_weights, f, indent=2)
        print(f"\n✅ Class weights saved: {weights_path}")
        
        print("\n" + "=" * 80)
        print("✅ DATA PREPROCESSING COMPLETE")
        print("=" * 80)
        print(f"\n📁 Output Files:")
        print(f"   Sample Images: {sample_viz_path}")
        print(f"   Augmentation Examples: {aug_viz_path}")
        print(f"   Class Weights: {weights_path}")
        
        return {
            'train_generator': train_gen,
            'val_generator': val_gen,
            'test_generator': test_gen,
            'class_weights': class_weights
        }


def main():
    """Main execution"""
    print("\n" + "=" * 80)
    print("विरासत (Virasat) - Data Preprocessing")
    print("Indian Heritage Monument Recognition System")
    print("=" * 80)
    
    # Initialize preprocessor
    preprocessor = DataPreprocessor(
        input_size=MODEL_CONFIG['input_size'],
        num_classes=MODEL_CONFIG['num_classes']
    )
    
    # Run full preprocessing
    results = preprocessor.run_full_preprocessing()
    
    print("\n🎉 Preprocessing completed successfully!")
    print("=" * 80)
    
    return results


if __name__ == "__main__":
    results = main()
