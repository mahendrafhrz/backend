"""
Preprocessing untuk UCI D2 dengan Anti-Data Leakage Protocol
Spesifikasi: Kelas 5A, Tugas P2

CRITICAL: Scaling parameters (mean, std) hanya dihitung dari batch TRAIN!
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from typing import Tuple, Dict, List
import yaml
from pathlib import Path


class D2Preprocessor:
    """Preprocessor dengan anti-leakage protocol untuk temporal data."""
    
    def __init__(self, config_path: str = "src/konfigurasi.yaml"):
        """Load konfigurasi."""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.scaler = None
        self.feature_cols = [f'f{i}' for i in range(1, 129)]  # f1-f128
        
    def get_batch_month_mapping(self) -> Dict[int, int]:
        """
        Mapping batch number ke bulan median.
        
        Returns:
            Dict {batch_num: median_month}
        """
        batch_months = {
            1: 1,
            2: 2,
            3: 3,
            4: 8,      # 8-9 -> median 8
            5: 13,     # 13-14 -> median 13
            6: 15,     # 15-16 -> median 15
            7: 20,     # 20-21 -> median 20
            8: 27,     # 24,30 -> median 27
            9: 27,     # 24,30 -> median 27
            10: 36
        }
        return batch_months
    
    def split_by_batches(
        self, 
        df: pd.DataFrame, 
        train_batches: List[int], 
        test_batch: int
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Split dataset berdasarkan batch numbers.
        
        Args:
            df: Full dataset
            train_batches: List of batch numbers untuk training
            test_batch: Batch number untuk testing
            
        Returns:
            (df_train, df_test)
        """
        df_train = df[df['batch'].isin(train_batches)].copy()
        df_test = df[df['batch'] == test_batch].copy()
        
        print(f"📊 Split Summary:")
        print(f"   Train batches: {train_batches} -> {len(df_train)} instances")
        print(f"   Test batch: {test_batch} -> {len(df_test)} instances")
        
        # Check class overlap
        train_classes = set(df_train['kelas'].unique())
        test_classes = set(df_test['kelas'].unique())
        missing_in_train = test_classes - train_classes
        
        if missing_in_train:
            print(f"   ⚠️  WARNING: Classes {missing_in_train} in test but NOT in train!")
            print(f"       Model will NOT be evaluated on these classes.")
        
        return df_train, df_test
    
    def fit_scaler(self, X_train: np.ndarray) -> StandardScaler:
        """
        Fit scaler HANYA pada data train.
        
        Args:
            X_train: Training features (N x 128)
            
        Returns:
            Fitted StandardScaler
        """
        self.scaler = StandardScaler()
        self.scaler.fit(X_train)
        
        print(f"✅ Scaler fitted on train data:")
        print(f"   Mean range: [{self.scaler.mean_.min():.6f}, {self.scaler.mean_.max():.6f}]")
        print(f"   Std range: [{self.scaler.scale_.min():.6f}, {self.scaler.scale_.max():.6f}]")
        
        return self.scaler
    
    def transform(self, X: np.ndarray) -> np.ndarray:
        """
        Transform data menggunakan scaler yang sudah di-fit.
        
        Args:
            X: Features to transform (N x 128)
            
        Returns:
            Scaled features
        """
        if self.scaler is None:
            raise ValueError("Scaler belum di-fit! Call fit_scaler() dulu.")
        
        return self.scaler.transform(X)
    
    def prepare_features_labels(
        self,
        df: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Extract features (X) dan labels (y) dari DataFrame.
        
        Args:
            df: DataFrame dengan kolom f1-f128 dan kelas
            
        Returns:
            (X, y) tuple
                X: (N, 128) features
                y: (N,) labels (1-6)
        """
        X = df[self.feature_cols].values.astype(np.float32)
        y = df['kelas'].values.astype(np.int32)
        
        return X, y
    
    def preprocess_fold(
        self,
        df: pd.DataFrame,
        train_batches: List[int],
        test_batch: int
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Full preprocessing pipeline untuk satu fold Leave-One-Batch-Out.
        
        Args:
            df: Full dataset
            train_batches: Batch numbers untuk training
            test_batch: Batch number untuk testing
            
        Returns:
            (X_train_scaled, y_train, X_test_scaled, y_test)
        """
        # 1. Split by batches
        df_train, df_test = self.split_by_batches(df, train_batches, test_batch)
        
        # 2. Extract features & labels
        X_train, y_train = self.prepare_features_labels(df_train)
        X_test, y_test = self.prepare_features_labels(df_test)
        
        # 3. Fit scaler on TRAIN only
        self.fit_scaler(X_train)
        
        # 4. Transform both train and test
        X_train_scaled = self.transform(X_train)
        X_test_scaled = self.transform(X_test)
        
        print(f"✅ Preprocessing complete:")
        print(f"   X_train: {X_train_scaled.shape}")
        print(f"   X_test: {X_test_scaled.shape}")
        print(f"   y_train classes: {np.unique(y_train)}")
        print(f"   y_test classes: {np.unique(y_test)}")
        
        return X_train_scaled, y_train, X_test_scaled, y_test
    
    def calculate_temporal_distance(
        self,
        train_batches: List[int],
        test_batch: int
    ) -> Tuple[int, int]:
        """
        Hitung jarak temporal antara train dan test.
        
        Args:
            train_batches: List of training batch numbers
            test_batch: Test batch number
            
        Returns:
            (batch_distance, month_distance)
        """
        # Batch distance: test_batch - max(train_batches)
        max_train_batch = max(train_batches)
        batch_distance = test_batch - max_train_batch
        
        # Month distance: month of test_batch - median month of train_batches
        batch_month_map = self.get_batch_month_mapping()
        
        train_months = [batch_month_map[b] for b in train_batches]
        median_train_month = int(np.median(train_months))
        test_month = batch_month_map[test_batch]
        
        month_distance = test_month - median_train_month
        
        return batch_distance, month_distance


def main():
    """Test preprocessor dengan satu fold."""
    print("=" * 70)
    print("D2 Preprocessor Test - Anti-Data Leakage Protocol")
    print("=" * 70)
    print()
    
    # Load dataset
    from muat import D2DatasetLoader
    loader = D2DatasetLoader(data_dir="data")
    df = loader.load_all_batches()
    
    print("\n" + "=" * 70)
    print("\n📝 Test Preprocessing Pipeline\n")
    
    # Initialize preprocessor
    preprocessor = D2Preprocessor(config_path="src/konfigurasi.yaml")
    
    # Test dengan satu fold: Train B1-B7, Test B8
    train_batches = [1, 2, 3, 4, 5, 6, 7]
    test_batch = 8
    
    print(f"Test fold: Train on {train_batches}, Test on {test_batch}\n")
    
    # Preprocess
    X_train, y_train, X_test, y_test = preprocessor.preprocess_fold(
        df, train_batches, test_batch
    )
    
    # Calculate temporal distance
    batch_dist, month_dist = preprocessor.calculate_temporal_distance(
        train_batches, test_batch
    )
    
    print(f"\n📏 Temporal Distance:")
    print(f"   Batch distance: {batch_dist}")
    print(f"   Month distance: {month_dist} bulan")
    
    # Verify scaling
    print(f"\n🔍 Verify Scaling:")
    print(f"   X_train mean: {X_train.mean():.6f} (should be ~0)")
    print(f"   X_train std: {X_train.std():.6f} (should be ~1)")
    print(f"   X_test mean: {X_test.mean():.6f} (may NOT be 0!)")
    print(f"   X_test std: {X_test.std():.6f} (may NOT be 1!)")
    print(f"   ⚠️  X_test menggunakan mean/std dari X_train (anti-leakage!)")
    
    print("\n" + "=" * 70)
    print("✅ Preprocessor Test Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
