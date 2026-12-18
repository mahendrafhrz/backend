"""
UCI D2 Dataset Loader (Gas Sensor Array Drift Dataset at Different Concentrations)
Spesifikasi: Kelas 5A, Tugas P2
DOI: 10.24432/C5MK6M
Lisensi: CC BY 4.0

Format libsvm: kelas;konsentrasi indeks:nilai indeks:nilai ...
16 sensors × 8 features = 128 total features
6 gas classes: 1=Etanol, 2=Etilena, 3=Amonia, 4=Asetaldehida, 5=Aseton, 6=Toluena
10 batches: B1-B10 (bulan 1, 2, 3, 8-9, 13-14, 15-16, 20-21, 24+30, 36)
"""

import hashlib
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd


class D2DatasetLoader:
    """Loader untuk UCI D2 dengan validasi SHA-256 dan parsing libsvm."""
    
    # Mapping kelas gas (1-indexed dari UCI)
    GAS_NAMES = {
        1: "Etanol",
        2: "Etilena", 
        3: "Amonia",
        4: "Asetaldehida",
        5: "Aseton",
        6: "Toluena"
    }
    
    # Expected batch files
    BATCH_FILES = [f"batch{i}.dat" for i in range(1, 11)]
    
    # Bulan pengambilan data per batch (dari metadata UCI)
    BATCH_MONTHS = {
        1: 1,
        2: 2,
        3: 3,
        4: (8, 9),     # range 2 bulan
        5: (13, 14),
        6: (15, 16),
        7: (20, 21),
        8: (24, 30),   # ada gap
        9: (24, 30),   # overlap dengan B8
        10: 36
    }
    
    def __init__(self, data_dir: str = "data"):
        """
        Args:
            data_dir: Path ke folder data/ yang berisi batch1.dat - batch10.dat
        """
        self.data_dir = Path(data_dir)
        self.checksums_file = self.data_dir / "checksums.sha256"
        
    def calculate_sha256(self, filepath: Path) -> str:
        """Hitung SHA-256 dari file."""
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def verify_checksums(self, save_if_missing: bool = True) -> Dict[str, str]:
        """
        Verifikasi atau buat checksums untuk semua batch files.
        
        Returns:
            Dict mapping filename -> SHA-256 hash
        """
        checksums = {}
        
        for batch_file in self.BATCH_FILES:
            filepath = self.data_dir / batch_file
            
            if not filepath.exists():
                raise FileNotFoundError(
                    f"❌ Batch file tidak ditemukan: {filepath}\n"
                    f"Pastikan dataset D2 sudah diunduh ke folder: {self.data_dir}"
                )
            
            hash_value = self.calculate_sha256(filepath)
            checksums[batch_file] = hash_value
            print(f"✅ {batch_file}: {hash_value}")
        
        # Save checksums
        if save_if_missing or not self.checksums_file.exists():
            with open(self.checksums_file, "w") as f:
                for filename, hash_val in checksums.items():
                    f.write(f"{hash_val}  {filename}\n")
            print(f"\n💾 Checksums disimpan ke: {self.checksums_file}")
        
        return checksums
    
    def parse_libsvm_line(self, line: str) -> Tuple[int, float, np.ndarray]:
        """
        Parse satu baris format libsvm UCI D2.
        
        Format: kelas;konsentrasi 1:val1 2:val2 ... 128:val128
        
        Returns:
            (kelas, konsentrasi, features_array)
        """
        line = line.strip()
        if not line:
            return None, None, None
        
        # Split awalan dan fitur
        parts = line.split(maxsplit=1)
        if len(parts) != 2:
            raise ValueError(f"Format baris tidak valid: {line[:50]}...")
        
        # Parse kelas dan konsentrasi
        prefix, features_str = parts
        kelas_str, konsentrasi_str = prefix.split(';')
        kelas = int(kelas_str)
        konsentrasi = float(konsentrasi_str)
        
        # Parse 128 fitur (indeks:nilai)
        features = np.zeros(128, dtype=np.float32)
        for item in features_str.split():
            if ':' not in item:
                continue
            idx_str, val_str = item.split(':')
            idx = int(idx_str) - 1  # Convert to 0-indexed
            features[idx] = float(val_str)
        
        return kelas, konsentrasi, features
    
    def load_batch(self, batch_num: int) -> pd.DataFrame:
        """
        Load satu batch file dan return DataFrame.
        
        Args:
            batch_num: Nomor batch (1-10)
            
        Returns:
            DataFrame dengan kolom: batch, kelas, gas_name, konsentrasi, f1-f128
        """
        batch_file = self.data_dir / f"batch{batch_num}.dat"
        
        if not batch_file.exists():
            raise FileNotFoundError(f"Batch file tidak ada: {batch_file}")
        
        rows = []
        with open(batch_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                kelas, konsentrasi, features = self.parse_libsvm_line(line)
                if kelas is None:
                    continue
                
                row = {
                    'batch': batch_num,
                    'kelas': kelas,
                    'gas_name': self.GAS_NAMES[kelas],
                    'konsentrasi': konsentrasi,
                }
                
                # Add 128 features
                for i, val in enumerate(features):
                    row[f'f{i+1}'] = val
                
                rows.append(row)
        
        df = pd.DataFrame(rows)
        print(f"📊 Batch {batch_num}: {len(df)} baris, "
              f"{df['kelas'].nunique()} kelas gas")
        
        return df
    
    def load_all_batches(self) -> pd.DataFrame:
        """
        Load semua 10 batch dan gabungkan.
        
        Returns:
            DataFrame lengkap dengan semua batch
        """
        print("🔄 Loading semua batch D2...\n")
        
        all_dfs = []
        for batch_num in range(1, 11):
            df = self.load_batch(batch_num)
            all_dfs.append(df)
        
        full_df = pd.concat(all_dfs, ignore_index=True)
        
        print(f"\n✅ Total: {len(full_df)} instances dari {full_df['batch'].nunique()} batches")
        print(f"   Features: 128 (f1-f128)")
        print(f"   Classes: {sorted(full_df['kelas'].unique())}")
        
        return full_df
    
    def get_statistics(self, df: pd.DataFrame) -> Dict:
        """
        Hitung statistik dataset untuk data card.
        
        Returns:
            Dict dengan statistik per batch dan overall
        """
        stats = {
            'total_instances': len(df),
            'num_batches': df['batch'].nunique(),
            'num_features': 128,
            'num_classes': 6,
            'gas_names': self.GAS_NAMES,
            'batch_months': self.BATCH_MONTHS,
            'per_batch': {}
        }
        
        for batch_num in sorted(df['batch'].unique()):
            batch_df = df[df['batch'] == batch_num]
            
            # Class distribution
            class_dist = batch_df['kelas'].value_counts().to_dict()
            
            # Concentration range per class
            conc_ranges = {}
            for kelas in sorted(batch_df['kelas'].unique()):
                kelas_df = batch_df[batch_df['kelas'] == kelas]
                conc_ranges[kelas] = {
                    'min': float(kelas_df['konsentrasi'].min()),
                    'max': float(kelas_df['konsentrasi'].max()),
                    'mean': float(kelas_df['konsentrasi'].mean())
                }
            
            stats['per_batch'][batch_num] = {
                'num_instances': len(batch_df),
                'class_distribution': class_dist,
                'concentration_ranges': conc_ranges,
                'month': self.BATCH_MONTHS[batch_num]
            }
        
        return stats


def main():
    """Test loader dan generate checksums + statistics."""
    print("=" * 70)
    print("UCI D2 Dataset Loader - Milestone M1")
    print("=" * 70)
    print()
    
    # Initialize loader
    loader = D2DatasetLoader(data_dir="data")
    
    # Step 1: Verify checksums
    print("📝 Step 1: Verifikasi Checksums\n")
    checksums = loader.verify_checksums(save_if_missing=True)
    
    print("\n" + "=" * 70)
    
    # Step 2: Load all batches
    print("\n📝 Step 2: Load Dataset\n")
    df = loader.load_all_batches()
    
    print("\n" + "=" * 70)
    
    # Step 3: Get statistics
    print("\n📝 Step 3: Statistik Dataset\n")
    stats = loader.get_statistics(df)
    
    # Print summary
    print(f"Total Instances: {stats['total_instances']}")
    print(f"Batches: {stats['num_batches']}")
    print(f"Features: {stats['num_features']}")
    print(f"Classes: {stats['num_classes']}")
    
    print("\n📊 Per-Batch Summary:")
    for batch_num, batch_stats in stats['per_batch'].items():
        print(f"\n  Batch {batch_num} (Bulan {batch_stats['month']}):")
        print(f"    Instances: {batch_stats['num_instances']}")
        print(f"    Classes: {list(batch_stats['class_distribution'].keys())}")
    
    print("\n" + "=" * 70)
    print("✅ M1 Complete! Next: Generate data/kartu_data_D2.md")
    print("=" * 70)
    
    return df, stats


if __name__ == "__main__":
    df, stats = main()
