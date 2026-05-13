"""
============================================================================
विरासत (Virasat) - Dataset Analysis Script
============================================================================
Comprehensive analysis of the Indian Heritage Monument dataset
"""

import os
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import from our config module
import config
DATASET_PATH = config.DATASET_PATH
METADATA_PATH = config.METADATA_PATH
MONUMENT_CATEGORIES = config.MONUMENT_CATEGORIES
LOGS_DIR = config.LOGS_DIR

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (15, 8)

class DatasetAnalyzer:
    """Analyze the heritage monument dataset"""
    
    def __init__(self, dataset_path, metadata_path=None):
        self.dataset_path = Path(dataset_path)
        self.metadata_path = Path(metadata_path) if metadata_path else None
        self.stats = {}
        
    def analyze_directory_structure(self):
        """Analyze directory structure and count images per category"""
        print("=" * 80)
        print("📁 ANALYZING DIRECTORY STRUCTURE")
        print("=" * 80)
        
        category_counts = {}
        total_images = 0
        
        # Walk through dataset directory
        for category_dir in sorted(self.dataset_path.iterdir()):
            if category_dir.is_dir():
                # Count images in this category
                image_files = list(category_dir.glob("*.jpg")) + \
                             list(category_dir.glob("*.jpeg")) + \
                             list(category_dir.glob("*.png"))
                
                count = len(image_files)
                category_counts[category_dir.name] = count
                total_images += count
        
        self.stats['category_counts'] = category_counts
        self.stats['total_images'] = total_images
        self.stats['num_categories'] = len(category_counts)
        
        print(f"\n✅ Total Images: {total_images:,}")
        print(f"✅ Total Categories: {len(category_counts)}")
        print(f"✅ Average Images per Category: {total_images / len(category_counts):.1f}")
        
        return category_counts
    
    def analyze_metadata(self):
        """Analyze metadata CSV if available"""
        if not self.metadata_path or not self.metadata_path.exists():
            print("\n⚠️  Metadata file not found, skipping metadata analysis")
            return None
        
        print("\n" + "=" * 80)
        print("📊 ANALYZING METADATA")
        print("=" * 80)
        
        # Read metadata
        df = pd.read_csv(self.metadata_path)
        
        print(f"\n✅ Metadata loaded: {len(df):,} entries")
        print(f"✅ Columns: {', '.join(df.columns)}")
        
        # Analyze image dimensions
        if 'width' in df.columns and 'height' in df.columns:
            print(f"\n📐 Image Dimensions:")
            print(f"   Width  - Min: {df['width'].min()}, Max: {df['width'].max()}, Mean: {df['width'].mean():.0f}")
            print(f"   Height - Min: {df['height'].min()}, Max: {df['height'].max()}, Mean: {df['height'].mean():.0f}")
            
            # Calculate aspect ratios
            df['aspect_ratio'] = df['width'] / df['height']
            print(f"   Aspect Ratio - Min: {df['aspect_ratio'].min():.2f}, Max: {df['aspect_ratio'].max():.2f}")
        
        self.stats['metadata'] = {
            'total_entries': len(df),
            'columns': list(df.columns),
            'width_stats': df['width'].describe().to_dict() if 'width' in df.columns else None,
            'height_stats': df['height'].describe().to_dict() if 'height' in df.columns else None
        }
        
        return df
    
    def analyze_class_distribution(self):
        """Analyze class distribution and identify imbalances"""
        print("\n" + "=" * 80)
        print("📊 CLASS DISTRIBUTION ANALYSIS")
        print("=" * 80)
        
        category_counts = self.stats.get('category_counts', {})
        
        if not category_counts:
            print("❌ No category counts available")
            return
        
        # Sort by count
        sorted_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        
        # Statistics
        counts = list(category_counts.values())
        mean_count = np.mean(counts)
        median_count = np.median(counts)
        std_count = np.std(counts)
        
        print(f"\n📈 Distribution Statistics:")
        print(f"   Mean:   {mean_count:.1f} images per category")
        print(f"   Median: {median_count:.0f} images per category")
        print(f"   Std Dev: {std_count:.1f}")
        print(f"   Min:    {min(counts)} images")
        print(f"   Max:    {max(counts)} images")
        
        # Identify imbalanced classes
        threshold_low = mean_count * 0.3  # Less than 30% of mean
        threshold_high = mean_count * 2.0  # More than 200% of mean
        
        low_count_categories = [cat for cat, count in category_counts.items() if count < threshold_low]
        high_count_categories = [cat for cat, count in category_counts.items() if count > threshold_high]
        
        print(f"\n⚠️  Class Imbalance Detected:")
        print(f"   Low count categories (< {threshold_low:.0f} images): {len(low_count_categories)}")
        print(f"   High count categories (> {threshold_high:.0f} images): {len(high_count_categories)}")
        
        # Show top 10 and bottom 10
        print(f"\n🔝 Top 10 Categories (Most Images):")
        for i, (cat, count) in enumerate(sorted_categories[:10], 1):
            print(f"   {i:2d}. {cat:40s} : {count:4d} images")
        
        print(f"\n🔻 Bottom 10 Categories (Least Images):")
        for i, (cat, count) in enumerate(sorted_categories[-10:], 1):
            print(f"   {i:2d}. {cat:40s} : {count:4d} images")
        
        self.stats['distribution'] = {
            'mean': mean_count,
            'median': median_count,
            'std': std_count,
            'min': min(counts),
            'max': max(counts),
            'low_count_categories': low_count_categories,
            'high_count_categories': high_count_categories
        }
    
    def visualize_distribution(self, save_path=None):
        """Create visualizations of class distribution"""
        print("\n" + "=" * 80)
        print("📊 CREATING VISUALIZATIONS")
        print("=" * 80)
        
        category_counts = self.stats.get('category_counts', {})
        
        if not category_counts:
            print("❌ No category counts available")
            return
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 2, figsize=(20, 12))
        fig.suptitle('विरासत (Virasat) - Dataset Distribution Analysis', fontsize=16, fontweight='bold')
        
        # 1. Bar plot of top 30 categories
        sorted_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        top_30 = sorted_categories[:30]
        
        categories_top = [cat[:30] for cat, _ in top_30]  # Truncate long names
        counts_top = [count for _, count in top_30]
        
        axes[0, 0].barh(categories_top, counts_top, color='#FF9933')
        axes[0, 0].set_xlabel('Number of Images', fontsize=12)
        axes[0, 0].set_title('Top 30 Categories by Image Count', fontsize=14, fontweight='bold')
        axes[0, 0].invert_yaxis()
        axes[0, 0].grid(axis='x', alpha=0.3)
        
        # 2. Histogram of image counts
        counts = list(category_counts.values())
        axes[0, 1].hist(counts, bins=30, color='#138808', alpha=0.7, edgecolor='black')
        axes[0, 1].set_xlabel('Number of Images per Category', fontsize=12)
        axes[0, 1].set_ylabel('Frequency', fontsize=12)
        axes[0, 1].set_title('Distribution of Images Across Categories', fontsize=14, fontweight='bold')
        axes[0, 1].axvline(np.mean(counts), color='red', linestyle='--', linewidth=2, label=f'Mean: {np.mean(counts):.1f}')
        axes[0, 1].axvline(np.median(counts), color='blue', linestyle='--', linewidth=2, label=f'Median: {np.median(counts):.0f}')
        axes[0, 1].legend()
        axes[0, 1].grid(alpha=0.3)
        
        # 3. Pie chart of top 10 categories
        top_10 = sorted_categories[:10]
        other_count = sum(count for _, count in sorted_categories[10:])
        
        pie_labels = [cat[:20] for cat, _ in top_10] + ['Others']
        pie_counts = [count for _, count in top_10] + [other_count]
        
        colors = plt.cm.Set3(range(len(pie_labels)))
        axes[1, 0].pie(pie_counts, labels=pie_labels, autopct='%1.1f%%', startangle=90, colors=colors)
        axes[1, 0].set_title('Top 10 Categories (% of Total Images)', fontsize=14, fontweight='bold')
        
        # 4. Box plot
        axes[1, 1].boxplot(counts, vert=True, patch_artist=True,
                          boxprops=dict(facecolor='#FF9933', alpha=0.7),
                          medianprops=dict(color='red', linewidth=2))
        axes[1, 1].set_ylabel('Number of Images', fontsize=12)
        axes[1, 1].set_title('Box Plot of Image Distribution', fontsize=14, fontweight='bold')
        axes[1, 1].grid(alpha=0.3)
        
        # Add statistics text
        stats_text = f"Total Images: {self.stats['total_images']:,}\n"
        stats_text += f"Total Categories: {self.stats['num_categories']}\n"
        stats_text += f"Mean: {np.mean(counts):.1f}\n"
        stats_text += f"Median: {np.median(counts):.0f}\n"
        stats_text += f"Std Dev: {np.std(counts):.1f}"
        
        axes[1, 1].text(1.15, 0.5, stats_text, transform=axes[1, 1].transAxes,
                       fontsize=12, verticalalignment='center',
                       bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        # Save figure
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Visualization saved: {save_path}")
        
        plt.close()
        
        return fig
    
    def generate_report(self, output_path=None):
        """Generate comprehensive analysis report"""
        print("\n" + "=" * 80)
        print("📝 GENERATING ANALYSIS REPORT")
        print("=" * 80)
        
        report = {
            'dataset_name': 'BharatDrishti Indian Heritage Dataset',
            'analysis_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
            'statistics': self.stats
        }
        
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            print(f"✅ Report saved: {output_path}")
        
        return report
    
    def run_full_analysis(self):
        """Run complete dataset analysis"""
        print("\n" + "=" * 80)
        print("🚀 STARTING FULL DATASET ANALYSIS")
        print("=" * 80)
        print(f"Dataset Path: {self.dataset_path}")
        print(f"Metadata Path: {self.metadata_path}")
        
        # Step 1: Analyze directory structure
        self.analyze_directory_structure()
        
        # Step 2: Analyze metadata
        self.analyze_metadata()
        
        # Step 3: Analyze class distribution
        self.analyze_class_distribution()
        
        # Step 4: Create visualizations
        viz_path = LOGS_DIR / "dataset_distribution.png"
        self.visualize_distribution(save_path=viz_path)
        
        # Step 5: Generate report
        report_path = LOGS_DIR / "dataset_analysis_report.json"
        self.generate_report(output_path=report_path)
        
        print("\n" + "=" * 80)
        print("✅ DATASET ANALYSIS COMPLETE")
        print("=" * 80)
        print(f"\n📊 Summary:")
        print(f"   Total Images: {self.stats['total_images']:,}")
        print(f"   Total Categories: {self.stats['num_categories']}")
        print(f"   Average per Category: {self.stats['total_images'] / self.stats['num_categories']:.1f}")
        print(f"\n📁 Output Files:")
        print(f"   Visualization: {viz_path}")
        print(f"   Report: {report_path}")
        
        return self.stats


def main():
    """Main execution"""
    print("\n" + "=" * 80)
    print("विरासत (Virasat) - Dataset Analysis")
    print("Indian Heritage Monument Recognition System")
    print("=" * 80)
    
    # Initialize analyzer
    analyzer = DatasetAnalyzer(
        dataset_path=DATASET_PATH,
        metadata_path=METADATA_PATH
    )
    
    # Run full analysis
    stats = analyzer.run_full_analysis()
    
    print("\n🎉 Analysis completed successfully!")
    print("=" * 80)
    
    return stats


if __name__ == "__main__":
    stats = main()
