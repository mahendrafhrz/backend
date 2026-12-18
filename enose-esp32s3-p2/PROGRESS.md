# Progress Tracking — ESP32-S3 P2 (6-Gas Drift Classification)

## ✅ Milestone M1: Dataset Loader + Data Card (COMPLETED)

**Tanggal:** 2026-12-15

### Deliverables:
- ✅ `src/muat.py` — UCI D2 dataset loader (libsvm format parser)
- ✅ `data/checksums.sha256` — SHA-256 hashes untuk 10 batch files
- ✅ `data/kartu_data_D2.md` — Comprehensive data card (K1-K14)
- ✅ Verifikasi total instances: **13,910** (match UCI metadata)

### Key Findings:
- 128 features (16 sensors × 8 features each)
- 6 gas classes (Etanol, Etilena, Amonia, Asetaldehida, Aseton, Toluena)
- 10 temporal batches (bulan 1 s.d. 36)
- **Toluena (kelas 6) missing di B3, B4, B5**
- Batch B7 (3,613) dan B10 (3,600) paling besar
- No missing values (NaN) in features

### Anti-Leakage Protocol Defined:
- ✅ Leave-One-Batch-Out Forward
- ✅ Scaling fit pada train only
- ✅ No random shuffling across batches
- ✅ Manifes uji harus di-commit sebelum tuning

---

## ✅ Milestone M2: Manifes Uji + Baseline Model (COMPLETED)

**Tanggal:** 2026-12-15

### Deliverables:
- ✅ `src/konfigurasi.yaml` — Training configuration
- ✅ `src/praproses.py` — Anti-leakage preprocessing (scaling fit pada train only)
- ✅ `src/latih.py` — Leave-One-Batch-Out Forward trainer
- ✅ `hasil/manifes_uji.json` — Frozen test manifest (Train B1-B8, Test B9)
- ✅ `hasil/skor_per_lipatan_baseline.csv` — Results by temporal distance
- ✅ `hasil/metrik_P2_baseline.json` — Full metrics with confusion matrices

### Baseline Model Results (Logistic Regression):
- **Mean Macro-F1**: 0.7731 ± 0.1110
- **Mean Balanced Acc**: 0.8341 ± 0.0814
- **Best Fold**: B1-B4 → B5 (Macro-F1: 0.9801, Balanced Acc: 0.9793)
- **Worst Fold**: B1-B1 → B2 (Macro-F1: 0.6660, Balanced Acc: 0.7473)

### Key Observations:
- ✅ **Drift Impact Visible**: Performance varies by temporal distance
  - Best: 11 months distance (B5)
  - Worst: 23 months distance (B10) - degradasi drift maksimal
- ⚠️ **Missing Class Handling**: Toluena (kelas 6) tidak ada di B3, B4, B5
- ✅ **Anti-Leakage Protocol Verified**: X_test mean ≠ 0, std ≠ 1 (correct!)

---

## ⏳ Milestone M3: Leave-One-Batch-Out Training (PENDING)

**Target:** Melatih model utama dengan validasi temporal

### Todo:
- [ ] Nested Cross-Validation per batch distance
- [ ] Model utama (compact untuk ESP32-S3): Decision Tree / Random Forest / SVM / Small MLP
- [ ] `hasil/skor_per_lipatan.csv` — Scores by batch & month distance
- [ ] `hasil/metrik_P2.json` — Full metrics (confusion matrix 6×6)

---

## ⏳ Milestone M4: Kuantisasi + Weight Export (PENDING)

**Target:** Export bobot model ke Rust array untuk ESP32-S3

### Todo:
- [ ] `tools/ekspor_bobot.py` — Quantize weights (int8) + generate `firmware/src/model.rs`
- [ ] `tools/buat_vektor_acuan.py` — 100 test vectors + expected outputs
- [ ] `hasil/vektor_acuan.csv` — Reference test vectors
- [ ] `firmware/src/model.rs` — Auto-generated Rust constants (BOBOT_Q, FITUR_RERATA, FITUR_SKALA)

---

## ⏳ Milestone M5: Firmware Inference Engine (PENDING)

**Target:** Build ESP32-S3 Rust firmware dengan offline inference test

### Todo:
- [ ] `firmware/Cargo.toml` — Rust project (Jalur B: std + esp-idf-svc)
- [ ] `firmware/src/main.rs` — Entry point (2 modes: replay & live)
- [ ] `firmware/src/inferensi.rs` — Pure inference (128→6, no network imports)
- [ ] `firmware/src/model.rs` — Generated weights
- [ ] `firmware/src/vektor_acuan.rs` — Embedded test vectors
- [ ] `hasil/uji_acuan_papan.csv` — On-board inference verification vs Python
- [ ] `hasil/waktu_inferensi.csv` — Latency measurement (median, p95, max)

---

## ⏳ Milestone M6: MQTT Client + P2 Format (PENDING)

**Target:** Implementasi komunikasi MQTT sesuai kontrak P2

### Todo:
- [ ] `firmware/src/jaringan.rs` — WiFi + MQTT client + LWT
- [ ] `firmware/src/telemetri.rs` — JSON payload P2 format + rate limiting
- [ ] `firmware/src/akuisisi.rs` — ADC reading (ADS1115 via I2C)
- [ ] `firmware/.env.contoh` — WiFi & MQTT credentials template
- [ ] `tools/penerbit_tiruan.py` — Mock MQTT publisher (`synthetic: true`)

---

## ⏳ Milestone M7: OTA 10-State Machine (PENDING)

**Target:** A/B partition OTA dengan rollback otomatis

### Todo:
- [ ] `firmware/src/ota.rs` — 10-state FSM (IDLE→...→CONFIRMED/ROLLED_BACK)
- [ ] `firmware/partisi.csv` — A/B partition table
- [ ] SHA-256 verification before reboot
- [ ] 3 self-tests: ADC, inference, MQTT
- [ ] Idempotent chunk writes (`offset = seq * chunk_size`)

---

## ⏳ Milestone M8: Documentation (PENDING)

**Target:** Gnuplot + LaTeX report

### Todo:
- [ ] `dok/gnuplot/kinerja_jarak_batch.gp` — Macro-F1 & Balanced Acc vs batch/month distance
- [ ] `dok/gnuplot/waktu_inferensi.gp` — Latency distribution
- [ ] `dok/dat/*.dat` — Data files for gnuplot
- [ ] `dok/laporan.tex` — Full LaTeX report
- [ ] `dok/referensi.bib` — Citations (UCI D2, Vergara et al. 2012, Rodriguez-Lujan et al. 2014)

---

## 📊 Current Status Summary

| Milestone | Status | Progress |
|-----------|--------|----------|
| M1 | ✅ Complete | 100% |
| M2 | ✅ Complete | 100% |
| M3 | 🔄 In Progress | 0% |
| M4 | ⏳ Pending | 0% |
| M5 | ⏳ Pending | 0% |
| M6 | ⏳ Pending | 0% |
| M7 | ⏳ Pending | 0% |
| M8 | ⏳ Pending | 0% |

**Overall Progress:** 25% (2/8 milestones)

---

## 🚀 Next Action

**Lanjut ke M2:** Generate manifes uji dan latih baseline model (Logistic Regression) dengan Leave-One-Batch-Out Forward protocol.

**Command:**
```bash
python src/latih.py --mode baseline --commit-manifest
```
