"""
============================================================================
विरासत (Virasat) - Data Splitting Script
============================================================================
Create train/validation/test splits with stratification
"""

import os
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
import json
import shutil
from collections import Counter

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import from our config module
import config
DATASET_PATH = config.DATASET_PATH
TRAINING_CONFIG = config.TRAINING_CONFIG
LOGS_DIR = config.LOGS_DIR
MONUMENT_CATEGORIES = config.MONUMENT_CATEGORIES


class DataSplitter:
    """Create stratified train/val/test splits"""
    
    def __init__(self, dataset_path, train_split=0.70, val_split=0.15, test_split=0.15, random_state=42):
        self.dataset_path = Path(dataset_path)
        self.train_split = train_split
        self.val_split = val_split
        self.test_split = test_split
        self.random_state = random_state
        
        # Validate splits
        assert abs((train_split + val_split + test_split) - 1.0) < 0.01, "Splits must sum to 1.0"
        
        self.data = []
        self.splits = {}
        
    def collect_image_paths(self):
        """Collect all image paths with their categories"""
        print("=" * 80)
        print("📁 COLLECTING IMAGE PATHS")
        print("=" * 80)
        
        image_extensions = {'.jpg', '.jpeg', '.png'}
        
        for category_dir in sorted(self.dataset_path.iterdir()):
            if category_dir.is_dir():
                category_name = category_dir.name
                
                # Get all images in this category
                for img_path in category_dir.iterdir():
                    if img_path.suffix.lower() in image_extensions:
                        self.data.append({
                            'path': str(img_path.relative_to(self.dataset_path.parent)),
                            'category': category_name,
                            'category_index': MONUMENT_CATEGORIES.index(category_name) if category_name in MONUMENT_CATEGORIES else -1
                        })
        
        print(f"✅ Collected {len(self.data):,} images from {len(set(d['category'] for d in self.data))} categories")
        
        return self.data
    
    def create_stratified_splits(self):
        """Create stratified train/val/test splits"""
        print("\n" + "=" * 80)
        print("🔀 CREATING STRATIFIED SPLITS")
        print("=" * 80)
        
        if not self.data:
            self.collect_image_paths()
        
        # Convert to DataFrame for easier manipulation
        df = pd.DataFrame(self.data)
        
        # Get category counts
        category_counts = df['category'].value_counts()
        print(f"\n📊 Category Distribution:")
        print(f"   Total categories: {len(category_counts)}")
        print(f"   Min images per category: {category_counts.min()}")
        print(f"   Max images per category: {category_counts.max()}")
        print(f"   Mean images per category: {category_counts.mean():.1f}")
        
        # Handle categories with few images (need at least 3 for stratified split)
        min_images_for_split = 3
        few_image_categories = category_counts[category_counts < min_images_for_split].index.tolist()
        
        if few_image_categories:
            print(f"\n⚠️  Found {len(few_image_categories)} categories with < {min_images_for_split} images")
            print(f"   These will be assigned to training set")
        
        # Separate few-image categories
        df_few = df[df['category'].isin(few_image_categories)]
        df_multi = df[~df['category'].isin(few_image_categories)]
        
        print(f"\n📊 Split Strategy:")
        print(f"   Multi-image categories: {len(df_multi)} images")
        print(f"   Few-image categories: {len(df_few)} images (→ train)")
        
        # First split: train vs (val + test)
        train_size = self.train_split
        temp_size = self.val_split + self.test_split
        
        if len(df_multi) > 0:
            X_train, X_temp, y_train, y_temp = train_test_split(
                df_multi['path'].values,
                df_multi['category'].values,
                train_size=train_size,
                stratify=df_multi['category'].values,
                random_state=self.random_state
            )
            
            # Check if temp split has enough samples per category for second split
            temp_category_counts = Counter(y_temp)
            temp_few_categories = [cat for cat, count in temp_category_counts.items() if count < 2]
            
            if temp_few_categories:
                print(f"\n⚠️  {len(temp_few_categories)} categories in temp split have < 2 images")
                print(f"   Moving these to training set")
                
                # Move few-category samples from temp to train
                temp_few_mask = np.isin(y_temp, temp_few_categories)
                X_train = np.concatenate([X_train, X_temp[temp_few_mask]])
                y_train = np.concatenate([y_train, y_temp[temp_few_mask]])
                X_temp = X_temp[~temp_few_mask]
                y_temp = y_temp[~temp_few_mask]
            
            # Second split: val vs test (only if we have enough samples)
            if len(X_temp) > 0:
                val_ratio = self.val_split / temp_size
                
                X_val, X_test, y_val, y_test = train_test_split(
                    X_temp,
                    y_temp,
                    train_size=val_ratio,
                    stratify=y_temp,
                    random_state=self.random_state
                )
            else:
                X_val, X_test = np.array([]), np.array([])
                y_val, y_test = np.array([]), np.array([])
        else:
            X_train, X_val, X_test = np.array([]), np.array([]), np.array([])
            y_train, y_val, y_test = np.array([]), np.array([]), np.array([])
        
        # Add few-image categories to train
        if len(df_few) > 0:
            if len(X_train) > 0:
                X_train = np.concatenate([X_train, df_few['path'].values])
                y_train = np.concatenate([y_train, df_few['category'].values])
            else:
                X_train = df_few['path'].values
                y_train = df_few['category'].values
        
        # Store splits
        self.splits = {
            'train': {'paths': X_train.tolist(), 'labels': y_train.tolist()},
            'val': {'paths': X_val.tolist(), 'labels': y_val.tolist()},
            'test': {'paths': X_test.tolist(), 'labels': y_test.tolist()}
        }
        
        # Print split statistics
        print(f"\n✅ Splits Created:")
        print(f"   Train: {len(X_train):,} images ({len(X_train)/len(self.data)*100:.1f}%)")
        print(f"   Val:   {len(X_val):,} images ({len(X_val)/len(self.data)*100:.1f}%)")
        print(f"   Test:  {len(X_test):,} images ({len(X_test)/len(self.data)*100:.1f}%)")
        
        # Verify category distribution
        print(f"\n📊 Category Distribution per Split:")
        train_cats = len(set(y_train))
        val_cats = len(set(y_val))
        test_cats = len(set(y_test))
        
        print(f"   Train: {train_cats} categories")
        print(f"   Val:   {val_cats} categories")
        print(f"   Test:  {test_cats} categories")
        
        return self.splits
    
    def save_splits(self, output_dir=None):
        """Save splits to JSON files"""
        print("\n" + "=" * 80)
        print("💾 SAVING SPLITS")
        print("=" * 80)
        
        if not self.splits:
            print("❌ No splits to save. Run create_stratified_splits() first.")
            return
        
        output_dir = Path(output_dir) if output_dir else LOGS_DIR
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save each split
        for split_name, split_data in self.splits.items():
            output_path = output_dir / f"{split_name}_split.json"
            
            with open(output_path, 'w') as f:
                json.dump(split_data, f, indent=2)
            
            print(f"✅ Saved {split_name} split: {output_path}")
        
        # Save summary
        summary = {
            'total_images': len(self.data),
            'train_split': self.train_split,
            'val_split': self.val_split,
            'test_split': self.test_split,
            'random_state': self.random_state,
            'train_count': len(self.splits['train']['paths']),
            'val_count': len(self.splits['val']['paths']),
            'test_count': len(self.splits['test']['paths']),
            'train_categories': len(set(self.splits['train']['labels'])),
            'val_categories': len(set(self.splits['val']['labels'])),
            'test_categories': len(set(self.splits['test']['labels']))
        }
        
        summary_path = output_dir / "splits_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"✅ Saved summary: {summary_path}")
        
        return output_dir
    
    def visualize_splits(self):
        """Create visualization of split distribution"""
        print("\n" + "=" * 80)
        print("📊 SPLIT DISTRIBUTION")
        print("=" * 80)
        
        if not self.splits:
            print("❌ No splits available")
            return
        
        # Count categories per split
        for split_name, split_data in self.splits.items():
            labels = split_data['labels']
            category_counts = Counter(labels)
            
            print(f"\n{split_name.upper()} Split:")
            print(f"   Total images: {len(labels):,}")
            print(f"   Unique categories: {len(category_counts)}")
            print(f"   Min images per category: {min(category_counts.values())}")
            print(f"   Max images per category: {max(category_counts.values())}")
            print(f"   Mean images per category: {np.mean(list(category_counts.values())):.1f}")
    
    def run_full_split(self):
        """Run complete splitting process"""
        print("\n" + "=" * 80)
        print("🚀 STARTING DATA SPLITTING")
        print("=" * 80)
        print(f"Dataset Path: {self.dataset_path}")
        print(f"Train/Val/Test: {self.train_split:.0%} / {self.val_split:.0%} / {self.test_split:.0%}")
        
        # Step 1: Collect image paths
        self.collect_image_paths()
        
        # Step 2: Create stratified splits
        self.create_stratified_splits()
        
        # Step 3: Visualize splits
        self.visualize_splits()
        
        # Step 4: Save splits
        output_dir = self.save_splits()
        
        print("\n" + "=" * 80)
        print("✅ DATA SPLITTING COMPLETE")
        print("=" * 80)
        print(f"\n📁 Output Directory: {output_dir}")
        print(f"   - train_split.json")
        print(f"   - val_split.json")
        print(f"   - test_split.json")
        print(f"   - splits_summary.json")
        
        return self.splits


def main():
    """Main execution"""
    print("\n" + "=" * 80)
    print("विरासत (Virasat) - Data Splitting")
    print("Indian Heritage Monument Recognition System")
    print("=" * 80)
    
    # Initialize splitter
    splitter = DataSplitter(
        dataset_path=DATASET_PATH,
        train_split=TRAINING_CONFIG['train_split'],
        val_split=TRAINING_CONFIG['val_split'],
        test_split=TRAINING_CONFIG['test_split'],
        random_state=42
    )
    
    # Run full split
    splits = splitter.run_full_split()
    
    print("\n🎉 Splitting completed successfully!")
    print("=" * 80)
    
    return splits


if __name__ == "__main__":
    splits = main()
