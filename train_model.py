import os
import json
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server environments
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Ensure static directories exist
os.makedirs('static/charts', exist_ok=True)

from generate_dataset import main as run_dataset_generation
from model import FakeNewsModelManager

def plot_confusion_matrices(metrics):
    """Generates and saves confusion matrix plots for each model."""
    sns.set_theme(style="dark")
    
    # Custom aesthetic color palette (dark theme friendly)
    plt.rcParams['figure.facecolor'] = '#1e1e24'
    plt.rcParams['axes.facecolor'] = '#1e1e24'
    plt.rcParams['text.color'] = '#ffffff'
    plt.rcParams['axes.labelcolor'] = '#ffffff'
    plt.rcParams['xtick.color'] = '#b3b3b3'
    plt.rcParams['ytick.color'] = '#b3b3b3'
    
    for model_name, data in metrics.items():
        cm = np.array(data['confusion_matrix'])
        plt.figure(figsize=(6, 5))
        
        # Plot heatmap
        sns.heatmap(
            cm, 
            annot=True, 
            fmt='d', 
            cmap='Blues', 
            cbar=False, 
            xticklabels=['Fake News', 'Real News'],
            yticklabels=['Fake News', 'Real News'],
            annot_kws={'size': 14, 'weight': 'bold', 'color': '#ffffff'}
        )
        
        plt.title(f'Confusion Matrix - {model_name.replace("_", " ").title()}', pad=20, fontsize=14, weight='bold')
        plt.ylabel('Actual Label', fontsize=12, labelpad=10)
        plt.xlabel('Predicted Label', fontsize=12, labelpad=10)
        plt.tight_layout()
        
        chart_path = f'static/charts/{model_name}_cm.png'
        plt.savefig(chart_path, dpi=150, facecolor='#1e1e24', edgecolor='none')
        plt.close()
        print(f"Confusion Matrix for {model_name} saved to {chart_path}")

def plot_comparison_chart(metrics):
    """Generates and saves comparative metrics chart across models."""
    plt.rcParams['figure.facecolor'] = '#1e1e24'
    plt.rcParams['axes.facecolor'] = '#1e1e24'
    plt.rcParams['text.color'] = '#ffffff'
    plt.rcParams['axes.labelcolor'] = '#ffffff'
    plt.rcParams['xtick.color'] = '#b3b3b3'
    plt.rcParams['ytick.color'] = '#b3b3b3'
    
    models = list(metrics.keys())
    pretty_names = [name.replace('_', ' ').title() for name in models]
    
    # Extract metrics
    accuracies = [metrics[m]['accuracy'] for m in models]
    precisions = [metrics[m]['precision'] for m in models]
    recalls = [metrics[m]['recall'] for m in models]
    f1_scores = [metrics[m]['f1_score'] for m in models]
    
    x = np.arange(len(models))
    width = 0.18
    
    plt.figure(figsize=(10, 6))
    
    # Modern cyber color palette
    plt.bar(x - 1.5*width, accuracies, width, label='Accuracy', color='#00f2fe')
    plt.bar(x - 0.5*width, precisions, width, label='Precision', color='#4facfe')
    plt.bar(x + 0.5*width, recalls, width, label='Recall', color='#ff0844')
    plt.bar(x + 1.5*width, f1_scores, width, label='F1-Score', color='#f9d423')
    
    plt.title('ML Model Performance Comparison', pad=25, fontsize=16, weight='bold')
    plt.xticks(x, pretty_names, fontsize=12, weight='bold')
    plt.ylabel('Score (0 - 1)', fontsize=12, labelpad=10)
    plt.ylim(0, 1.1)
    
    # Styling details
    plt.grid(True, linestyle='--', alpha=0.1, color='#ffffff')
    plt.legend(facecolor='#1e1e24', edgecolor='#333333', loc='lower left')
    plt.tight_layout()
    
    chart_path = 'static/charts/model_comparison.png'
    plt.savefig(chart_path, dpi=150, facecolor='#1e1e24', edgecolor='none')
    plt.close()
    print(f"Comparison chart saved to {chart_path}")

def main():
    print("=== Training ML Models for Fake News Detection System ===")
    
    # 1. Ensure dataset is generated
    if not os.path.exists('dataset/Fake.csv') or not os.path.exists('dataset/True.csv'):
        print("Dataset not found. Generating synthetic dataset...")
        run_dataset_generation()
        
    # 2. Train models and fetch metrics
    manager = FakeNewsModelManager()
    metrics = manager.train_and_evaluate()
    
    # 3. Save metrics summary as JSON for use in templates/history/compare routes
    metrics_path = 'static/model_metrics.json'
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=4)
    print(f"Metrics saved to {metrics_path}")
    
    # 4. Generate visual graphs
    plot_confusion_matrices(metrics)
    plot_comparison_chart(metrics)
    
    print("\nTraining completed successfully! Models and graphics generated.")

if __name__ == "__main__":
    main()
