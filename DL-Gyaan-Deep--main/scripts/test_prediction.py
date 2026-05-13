"""
============================================================================
विरासत (Virasat) - Test Prediction
============================================================================
Test model prediction on sample images
"""

import os
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import config
import config

# TensorFlow imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_USE_LEGACY_KERAS'] = '1'
import tensorflow as tf
from tensorflow import keras


def load_model(model_path: str = None):
    """Load trained model"""
    if model_path is None:
        # Try final model first
        model_path = config.MODELS_DIR / "virasat_efficientnet_b3_final.h5"
        
        if not model_path.exists():
            # Try checkpoint
            model_path = config.CHECKPOINTS_DIR / "virasat_best_model.h5"
    
    if not Path(model_path).exists():
        print(f"❌ Model not found: {model_path}")
        print("Please train the model first using: python scripts/train_model.py")
        return None
    
    print(f"📥 Loading model from: {model_path}")
    try:
        model = keras.models.load_model(str(model_path))
        print("✅ Model loaded successfully!")
        return model
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return None


def preprocess_image(image_path: str, target_size: int = 300):
    """Preprocess image for prediction"""
    # Load image
    img = Image.open(image_path)
    
    # Convert to RGB if needed
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Resize
    img = img.resize((target_size, target_size))
    
    # Convert to array
    img_array = np.array(img)
    
    # Normalize
    img_array = img_array.astype('float32') / 255.0
    
    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array


def predict_image(model, image_path: str, top_k: int = 5):
    """Predict monument from image"""
    print(f"\n🔍 Analyzing: {image_path}")
    
    # Preprocess
    img_array = preprocess_image(image_path, config.MODEL_CONFIG['input_size'])
    
    # Predict
    predictions = model.predict(img_array, verbose=0)
    
    # Get top k predictions
    top_k_indices = np.argsort(predictions[0])[-top_k:][::-1]
    top_k_probs = predictions[0][top_k_indices]
    
    # Display results
    print(f"\n📊 Top {top_k} Predictions:")
    print("-" * 80)
    
    results = []
    for i, (idx, prob) in enumerate(zip(top_k_indices, top_k_probs), 1):
        monument_name = config.get_category_name(idx)
        print(f"{i}. {monument_name:50s} {prob:6.2%}")
        results.append({
            "rank": i,
            "monument_name": monument_name,
            "confidence": float(prob)
        })
    
    return results


def test_random_samples(model, num_samples: int = 5):
    """Test on random samples from dataset"""
    print("\n" + "=" * 80)
    print("🎲 TESTING ON RANDOM SAMPLES")
    print("=" * 80)
    
    # Get random images from dataset
    dataset_path = config.DATASET_PATH
    
    if not dataset_path.exists():
        print(f"❌ Dataset not found: {dataset_path}")
        return
    
    # Get all image files
    image_files = []
    for category_dir in dataset_path.iterdir():
        if category_dir.is_dir():
            for img_file in category_dir.glob("*.jpg"):
                image_files.append((img_file, category_dir.name))
    
    if not image_files:
        print("❌ No images found in dataset")
        return
    
    # Select random samples
    import random
    random.seed(42)
    samples = random.sample(image_files, min(num_samples, len(image_files)))
    
    # Test each sample
    correct = 0
    total = 0
    
    for img_path, true_category in samples:
        print("\n" + "=" * 80)
        print(f"📸 Image: {img_path.name}")
        print(f"🏛️  True Category: {true_category}")
        
        results = predict_image(model, str(img_path), top_k=5)
        
        # Check if correct
        predicted_category = results[0]['monument_name']
        is_correct = predicted_category == true_category
        
        if is_correct:
            print("✅ CORRECT!")
            correct += 1
        else:
            print(f"❌ INCORRECT (Predicted: {predicted_category})")
        
        total += 1
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 TEST SUMMARY")
    print("=" * 80)
    print(f"Total samples: {total}")
    print(f"Correct predictions: {correct}")
    print(f"Accuracy: {correct/total:.2%}")


def test_specific_image(model, image_path: str):
    """Test on a specific image"""
    print("\n" + "=" * 80)
    print("🖼️  TESTING SPECIFIC IMAGE")
    print("=" * 80)
    
    if not Path(image_path).exists():
        print(f"❌ Image not found: {image_path}")
        return
    
    results = predict_image(model, image_path, top_k=5)
    
    # Save results
    output_path = config.LOGS_DIR / "prediction_result.json"
    with open(output_path, 'w') as f:
        json.dump({
            "image_path": image_path,
            "predictions": results
        }, f, indent=2)
    
    print(f"\n✅ Results saved: {output_path}")


def main():
    """Main execution"""
    import argparse
    
    # Set UTF-8 encoding for Windows
    if sys.platform == 'win32':
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    
    parser = argparse.ArgumentParser(description="Test Virasat model predictions")
    parser.add_argument("--image", type=str, help="Path to specific image to test")
    parser.add_argument("--random", type=int, default=5, help="Number of random samples to test")
    parser.add_argument("--model", type=str, help="Path to model file")
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("विरासत (Virasat) - Test Predictions")
    print("Indian Heritage Monument Recognition System")
    print("=" * 80)
    
    # Load model
    model = load_model(args.model)
    
    if model is None:
        return
    
    # Test specific image or random samples
    if args.image:
        test_specific_image(model, args.image)
    else:
        test_random_samples(model, args.random)
    
    print("\n" + "=" * 80)
    print("✅ TESTING COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
