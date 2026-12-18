"""
Training Pipeline untuk UCI D2 P2 dengan Leave-One-Batch-Out Forward
Spesifikasi: Kelas 5A, Tugas P2

Protokol Anti-Leakage:
1. Train pada batch awal, test pada batch lebih baru
2. Scaling fit pada train only
3. Manifes uji di-commit sebelum hyperparameter tuning
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, 
    classification_report, confusion_matrix, f1_score
)

from muat import D2DatasetLoader
from praproses import D2Preprocessor


class P2Trainer:
    """Trainer untuk model P2 dengan Leave-One-Batch-Out Forward protocol."""
    
    def __init__(self, config_path: str = "src/konfigurasi.yaml"):
        """Load konfigurasi."""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.results = []
        
    def generate_manifes_uji(
        self,
        train_batches: List[int],
        test_batch: int,
        df: pd.DataFrame,
        save_path: str = "hasil/manifes_uji.json"
    ) -> str:
        """
        Generate dan save manifes uji (harus di-commit sebelum tuning!).
        
        Args:
            train_batches: List of training batch numbers
            test_batch: Test batch number
            df: Full dataset untuk hitung jumlah baris
            save_path: Path untuk save JSON
            
        Returns:
            SHA-256 hash dari manifes
        """
        num_train = len(df[df['batch'].isin(train_batches)])
        num_test = len(df[df['batch'] == test_batch])
        
        manifes = {
            "schema_version": "1.0",
            "dataset": "UCI D2",
            "dataset_doi": "10.24432/C5MK6M",
            "protocol": "leave_one_batch_out_forward",
            "batch_latih": train_batches,
            "batch_uji": test_batch,
            "jumlah_baris_latih": int(num_train),
            "jumlah_baris_uji": int(num_test),
            "seed": self.config['random_seed'],
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "warning": "JANGAN ubah file ini setelah commit! Perubahan = data leakage!"
        }
        
        # Save to file
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, 'w') as f:
            json.dump(manifes, f, indent=2)
        
        # Calculate SHA-256
        manifes_str = json.dumps(manifes, sort_keys=True)
        sha256_hash = hashlib.sha256(manifes_str.encode()).hexdigest()
        
        print(f"📝 Manifes Uji Generated:")
        print(f"   Train batches: {train_batches}")
        print(f"   Test batch: {test_batch}")
        print(f"   Train instances: {num_train}")
        print(f"   Test instances: {num_test}")
        print(f"   SHA-256: {sha256_hash[:16]}...")
        print(f"   ⚠️  COMMIT file ini ke Git SEBELUM tuning hyperparameter!")
        
        return sha256_hash
    
    def train_baseline(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray
    ) -> LogisticRegression:
        """
        Train baseline model (Logistic Regression).
        
        Args:
            X_train: Training features (N x 128)
            y_train: Training labels (N,)
            
        Returns:
            Trained model
        """
        params = self.config['model_baseline']['params']
        
        print(f"\n🤖 Training Baseline Model: LogisticRegression")
        print(f"   Parameters: {params}")
        
        model = LogisticRegression(**params)
        model.fit(X_train, y_train)
        
        print(f"   ✅ Training complete!")
        print(f"   Classes: {model.classes_}")
        print(f"   Coefficients shape: {model.coef_.shape}")
        
        return model
    
    def train_main_model(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray
    ) -> RandomForestClassifier:
        """
        Train main model (Random Forest untuk ESP32-S3).
        
        Args:
            X_train: Training features
            y_train: Training labels
            
        Returns:
            Trained model
        """
        params = self.config['model_main']['params']
        
        print(f"\n🤖 Training Main Model: RandomForest")
        print(f"   Parameters: {params}")
        
        model = RandomForestClassifier(**params)
        model.fit(X_train, y_train)
        
        print(f"   ✅ Training complete!")
        print(f"   Classes: {model.classes_}")
        print(f"   Num trees: {model.n_estimators}")
        
        return model
    
    def evaluate(
        self,
        model,
        X_test: np.ndarray,
        y_test: np.ndarray,
        train_batches: List[int],
        test_batch: int,
        num_train: int = None
    ) -> Dict:
        """
        Evaluate model dan hitung semua metrik.
        
        Args:
            model: Trained model
            X_test: Test features
            y_test: Test labels
            train_batches: Training batch numbers
            test_batch: Test batch number
            
        Returns:
            Dict dengan semua metrik
        """
        # Predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test) if hasattr(model, 'predict_proba') else None
        
        # Primary metrics
        macro_f1 = f1_score(y_test, y_pred, average='macro', zero_division=0)
        balanced_acc = balanced_accuracy_score(y_test, y_pred)
        
        # Secondary metrics
        accuracy = accuracy_score(y_test, y_pred)
        
        # Per-class metrics
        # Handle missing classes in y_test
        test_classes = np.unique(y_test)
        gas_names = [self.config['dataset']['gas_names'][i] for i in test_classes]
        
        report = classification_report(
            y_test, y_pred,
            labels=test_classes,
            target_names=gas_names,
            output_dict=True,
            zero_division=0
        )
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred, labels=model.classes_)
        
        # Temporal distance
        preprocessor = D2Preprocessor()
        batch_dist, month_dist = preprocessor.calculate_temporal_distance(
            train_batches, test_batch
        )
        
        metrics = {
            'train_batches': train_batches,
            'test_batch': test_batch,
            'batch_distance': batch_dist,
            'month_distance': month_dist,
            'num_train': num_train if num_train else 0,
            'num_test': len(X_test),
            'macro_f1': float(macro_f1),
            'balanced_accuracy': float(balanced_acc),
            'accuracy': float(accuracy),
            'per_class_metrics': report,
            'confusion_matrix': cm.tolist(),
            'classes': model.classes_.tolist()
        }
        
        print(f"\n📊 Evaluation Results:")
        print(f"   Batch distance: {batch_dist}, Month distance: {month_dist}")
        print(f"   Macro-F1: {macro_f1:.4f}")
        print(f"   Balanced Accuracy: {balanced_acc:.4f}")
        print(f"   Accuracy: {accuracy:.4f}")
        
        return metrics
    
    def leave_one_batch_out_cv(
        self,
        df: pd.DataFrame,
        model_type: str = "baseline"
    ) -> List[Dict]:
        """
        Leave-One-Batch-Out Forward Cross-Validation.
        
        Args:
            df: Full dataset
            model_type: "baseline" or "main"
            
        Returns:
            List of evaluation results per fold
        """
        print(f"\n{'='*70}")
        print(f"Leave-One-Batch-Out Forward CV ({model_type.upper()})")
        print(f"{'='*70}\n")
        
        preprocessor = D2Preprocessor()
        results = []
        
        # Define folds: Train pada B1-Bi, Test pada Bi+1
        # Start dari B2 sebagai test (train B1), hingga B10 sebagai test (train B1-B9)
        for test_batch in range(2, 11):  # B2 s.d. B10
            train_batches = list(range(1, test_batch))
            
            print(f"\n{'='*70}")
            print(f"Fold: Train B{train_batches[0]}-B{train_batches[-1]}, Test B{test_batch}")
            print(f"{'='*70}")
            
            # Preprocess
            X_train, y_train, X_test, y_test = preprocessor.preprocess_fold(
                df, train_batches, test_batch
            )
            
            # Train
            if model_type == "baseline":
                model = self.train_baseline(X_train, y_train)
            else:
                model = self.train_main_model(X_train, y_train)
            
            # Evaluate
            metrics = self.evaluate(
                model, X_test, y_test,
                train_batches, test_batch,
                num_train=len(X_train)
            )
            
            results.append(metrics)
        
        return results
    
    def save_results(
        self,
        results: List[Dict],
        model_type: str = "baseline"
    ):
        """
        Save hasil evaluasi ke CSV dan JSON.
        
        Args:
            results: List of evaluation results
            model_type: "baseline" or "main"
        """
        # Save to CSV (for gnuplot)
        rows = []
        for r in results:
            rows.append({
                'train_batches': f"B{r['train_batches'][0]}-B{r['train_batches'][-1]}",
                'test_batch': f"B{r['test_batch']}",
                'batch_distance': r['batch_distance'],
                'month_distance': r['month_distance'],
                'macro_f1': r['macro_f1'],
                'balanced_accuracy': r['balanced_accuracy'],
                'accuracy': r['accuracy'],
                'num_test': r['num_test']
            })
        
        df_results = pd.DataFrame(rows)
        csv_path = f"hasil/skor_per_lipatan_{model_type}.csv"
        Path(csv_path).parent.mkdir(parents=True, exist_ok=True)
        df_results.to_csv(csv_path, index=False)
        print(f"\n💾 Results saved to: {csv_path}")
        
        # Save to JSON (full details)
        json_path = f"hasil/metrik_P2_{model_type}.json"
        with open(json_path, 'w') as f:
            json.dump({
                'model_type': model_type,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'config': self.config,
                'results': results
            }, f, indent=2)
        print(f"💾 Detailed metrics saved to: {json_path}")
        
        # Print summary
        print(f"\n📈 Summary Statistics:")
        print(f"   Mean Macro-F1: {df_results['macro_f1'].mean():.4f} ± {df_results['macro_f1'].std():.4f}")
        print(f"   Mean Balanced Acc: {df_results['balanced_accuracy'].mean():.4f} ± {df_results['balanced_accuracy'].std():.4f}")


def main():
    """Main training pipeline."""
    import sys
    
    # Fix console encoding untuk Windows
    if sys.platform == 'win32':
        import os
        os.system('chcp 65001 > nul')
    
    parser = argparse.ArgumentParser(description="Train UCI D2 P2 models")
    parser.add_argument(
        '--mode',
        choices=['baseline', 'main', 'both'],
        default='baseline',
        help='Model to train: baseline (LogReg), main (RF), or both'
    )
    parser.add_argument(
        '--commit-manifest',
        action='store_true',
        help='Generate and save manifes_uji.json'
    )
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("UCI D2 P2 Training Pipeline")
    print("=" * 70)
    print()
    
    # Load dataset
    print("📂 Loading Dataset...")
    loader = D2DatasetLoader(data_dir="data")
    df = loader.load_all_batches()
    
    # Initialize trainer
    trainer = P2Trainer()
    
    # Generate manifes uji (if requested)
    if args.commit_manifest:
        print("\n" + "=" * 70)
        print("📝 Generating Manifes Uji")
        print("=" * 70)
        
        config = trainer.config['protocol']['final_evaluation']
        trainer.generate_manifes_uji(
            train_batches=config['train_batches'],
            test_batch=config['test_batch'],
            df=df
        )
        
        print("\n⚠️  IMPORTANT: Commit hasil/manifes_uji.json to Git NOW!")
        print("   Command: git add hasil/manifes_uji.json && git commit -m 'Freeze test manifest for P2'")
    
    # Train baseline
    if args.mode in ['baseline', 'both']:
        print("\n" + "=" * 70)
        print("🚀 Training Baseline Model")
        print("=" * 70)
        
        results_baseline = trainer.leave_one_batch_out_cv(df, model_type='baseline')
        trainer.save_results(results_baseline, model_type='baseline')
    
    # Train main model
    if args.mode in ['main', 'both']:
        print("\n" + "=" * 70)
        print("🚀 Training Main Model")
        print("=" * 70)
        
        results_main = trainer.leave_one_batch_out_cv(df, model_type='main')
        trainer.save_results(results_main, model_type='main')
    
    print("\n" + "=" * 70)
    print("✅ Training Pipeline Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
