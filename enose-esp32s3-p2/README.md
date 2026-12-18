# E-Nose ESP32-S3 P2 — 6-Gas Classification (Drift-Resistant)

**Proyek:** Sistem IoT Terintegrasi untuk Inferensi Sensor Gas  
**Hardware:** ESP32-S3-WROOM-1-N16R8 (16MB Flash, 8MB PSRAM)  
**Dataset:** UCI D2 (Gas Sensor Array Drift Dataset at Different Concentrations)  
**Task:** Klasifikasi 6 Gas Tahan Drift  
**Model:** 128 features → 6 classes (Etanol, Etilena, Amonia, Asetaldehida, Aseton, Toluena)

## 📊 Dataset D2 (UCI ML Repository)

- **DOI:** 10.24432/C5MK6M
- **Lisensi:** CC BY 4.0
- **Total Instances:** 13,910
- **Batches:** 10 temporal batches (B1-B10, bulan ke-1 s.d. bulan ke-36)
- **Format:** libsvm dengan awalan `kelas;konsentrasi` + 128 fitur `indeks:nilai`

## 🎯 Anti-Data Leakage Protocol

✅ **Leave-One-Batch-Out Forward** (train pada batch awal, test pada batch lebih baru)  
✅ **No shuffling** across batches  
✅ **Scaling parameters** (mean/std) dihitung HANYA dari batch latih  
✅ **Manifes uji** di-commit SEBELUM hyperparameter tuning

## 🏗️ Project Structure

```
enose-esp32s3-p2/
├── data/                   # Dataset D2 & checksums
├── src/                    # Python training pipeline
├── tools/                  # Weight export & test vectors
├── hasil/                  # Training results & metrics
├── firmware/               # ESP32-S3 Embedded Rust
└── dok/                    # LaTeX report & gnuplot
```

## 🚀 Milestones

- **M1:** Dataset loader + data card ✅ (In Progress)
- **M2:** Manifes uji + baseline model
- **M3:** Leave-One-Batch-Out training
- **M4:** Quantization + weight export to Rust
- **M5:** Firmware inference engine (offline test)
- **M6:** MQTT client + P2 format
- **M7:** OTA 10-state machine
- **M8:** Gnuplot + LaTeX report

## 🔗 Backend Integration

**Production URL:** https://enose-dashboard-app.azurewebsites.net  
**Dashboard:** /dashboard_new (IoT 5C panels D1-D6)  
**MQTT Topic:** `iot5/{tenant}/{device_id}/telemetry/inference`

## 📝 Requirements

- Python 3.9+
- Rust (esp-rs toolchain)
- ESP-IDF v5.1+
- gnuplot 5.4+
- LaTeX (texlive-full)

## 🛠️ Quick Start

```bash
# 1. Setup Python environment
cd C:\Users\User\group-a2-c12-iot\enose-esp32s3-p2
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 2. Load dataset D2
python src/muat.py

# 3. Train model
python src/latih.py

# 4. Export weights to Rust
python tools/ekspor_bobot.py

# 5. Build firmware
cd firmware
cargo build --release

# 6. Flash ESP32-S3
cargo espflash flash --monitor
```

## 📄 License

Dataset: CC BY 4.0 (UCI)  
Code: MIT License
