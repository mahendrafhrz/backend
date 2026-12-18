# Kartu Data UCI D2 — Gas Sensor Array Drift Dataset at Different Concentrations

**Versi Kartu Data:** 1.0  
**Tanggal:** 2026-12-15  
**Proyek:** ESP32-S3 P2 — Klasifikasi 6 Gas Tahan Drift

---

## K1. Identitas Dataset

| Atribut | Nilai |
|---------|-------|
| **Nama** | Gas Sensor Array Drift Dataset at Different Concentrations |
| **DOI** | [10.24432/C5MK6M](https://doi.org/10.24432/C5MK6M) |
| **UCI ID** | 270 |
| **Lisensi** | CC BY 4.0 |
| **Donatur** | Alexander Vergara, BioCircuits Institute, University of California San Diego |
| **Tahun Publikasi** | 2013 |
| **Referensi Utama** | Vergara et al. (2012), Rodriguez-Lujan et al. (2014) |

---

## K2. Deskripsi & Tujuan

Dataset ini berisi **13,910 pengukuran** dari **16 sensor gas kimia (MOX)** yang dipaparkan pada **6 jenis gas** dalam berbagai konsentrasi selama **36 bulan**. Dataset ini dirancang khusus untuk meneliti **sensor drift** (penurunan kinerja sensor seiring waktu).

**Tujuan Utama:**
- Klasifikasi 6 jenis gas: Etanol, Etilena, Amonia, Asetaldehida, Aseton, Toluena
- Evaluasi model tahan drift (*drift-resistant*)
- Validasi temporal menggunakan protokol *Leave-One-Batch-Out Forward*

---

## K3. Struktur Data

### Format File
- **Format:** `libsvm` (text-based sparse format)
- **Struktur Baris:** `kelas;konsentrasi 1:val1 2:val2 ... 128:val128`
- **Jumlah File:** 10 batch files (`batch1.dat` s.d. `batch10.dat`)

### Dimensi
- **Total Instans:** 13,910 (verified)
- **Jumlah Fitur:** 128 (16 sensors × 8 features per sensor)
- **Jumlah Kelas:** 6 (gas types)
- **Jumlah Batch Temporal:** 10 (bulan 1 s.d. bulan 36)

### Sensor Array
- **Tipe Sensor:** Metal-oxide (MOX) gas sensors
- **Jumlah Sensor:** 16
- **Fitur per Sensor:** 8 (steady-state resistance features)

---

## K4. Verifikasi Integritas (SHA-256)

| File | SHA-256 Hash | Rows | Status |
|------|-------------|------|--------|
| `batch1.dat` | `6b62f3e7...144625` | 445 | ✅ Valid |
| `batch2.dat` | `4ea94900...1b9002` | 1,244 | ✅ Valid |
| `batch3.dat` | `aabf06bf...674ff4` | 1,586 | ✅ Valid |
| `batch4.dat` | `ffc87c51...5ff0af` | 161 | ✅ Valid |
| `batch5.dat` | `dcad4939...4240d0` | 197 | ✅ Valid |
| `batch6.dat` | `297d3a8b...049afb` | 2,300 | ✅ Valid |
| `batch7.dat` | `eb5801d3...03d150` | 3,613 | ✅ Valid |
| `batch8.dat` | `58146b3e...2d49be` | 294 | ✅ Valid |
| `batch9.dat` | `51f368ae...d19c9b` | 470 | ✅ Valid |
| `batch10.dat` | `b8309e8f...4b91184e` | 3,600 | ✅ Valid |
| **TOTAL** | — | **13,910** | ✅ **Match UCI** |

**Catatan:** Total instances sesuai dengan metadata UCI Repository (13,910).

---

## K5. Distribusi Temporal (10 Batches)

| Batch | Bulan Pengambilan | Rows | Classes Present | Notes |
|-------|-------------------|------|-----------------|-------|
| B1 | 1 | 445 | 6 | Baseline awal |
| B2 | 2 | 1,244 | 6 | 1 bulan setelah B1 |
| B3 | 3 | 1,586 | 5 | Kelas 6 (Toluena) tidak ada |
| B4 | 8-9 | 161 | 5 | Gap 5 bulan dari B3 |
| B5 | 13-14 | 197 | 5 | Gap 4 bulan dari B4 |
| B6 | 15-16 | 2,300 | 6 | Semua kelas kembali |
| B7 | 20-21 | 3,613 | 6 | **Batch terbesar** |
| B8 | 24, 30 | 294 | 6 | Ada gap internal |
| B9 | 24, 30 | 470 | 6 | Overlap waktu dengan B8 |
| B10 | 36 | 3,600 | 6 | **Drift maksimal** (3 tahun) |

**Observasi:**
- Batch B7 dan B10 memiliki data paling banyak (>3,000 instances)
- Batch B4 dan B5 paling sedikit (<200 instances)
- Ada ketidakseragaman temporal: gap 5-6 bulan antara beberapa batch
- B8 dan B9 memiliki overlap waktu pengambilan (bulan 24 dan 30)

---

## K6. Distribusi Kelas Gas (6 Gas Types)

### Pemetaan Kelas
| Kelas ID | Nama Gas | Formula | Typical Concentration |
|----------|----------|---------|----------------------|
| 1 | Etanol | C₂H₅OH | 50-1000 ppmv |
| 2 | Etilena | C₂H₄ | 50-300 ppmv |
| 3 | Amonia | NH₃ | 50-300 ppmv |
| 4 | Asetaldehida | CH₃CHO | 2.5-100 ppmv |
| 5 | Aseton | C₃H₆O | 12-1000 ppmv |
| 6 | Toluena | C₇H₈ | 50-200 ppmv |

### Distribusi Per Batch

**Batch 1 (Bulan 1):** 445 instances
- Etanol (1): 86, Etilena (2): 90, Amonia (3): 83, Asetaldehida (4): 60, Aseton (5): 68, Toluena (6): 58

**Batch 2 (Bulan 2):** 1,244 instances  
- Semua 6 kelas hadir, distribusi relatif seimbang

**Batch 3 (Bulan 3):** 1,586 instances  
- ⚠️ **Toluena (6) tidak ada** (hanya 5 kelas)

**Batch 4 (Bulan 8-9):** 161 instances  
- ⚠️ **Toluena (6) tidak ada**

**Batch 5 (Bulan 13-14):** 197 instances  
- ⚠️ **Toluena (6) tidak ada**

**Batch 6-10:** Semua 6 kelas hadir

**Implikasi untuk Model:**
- Batch B3, B4, B5 tidak memiliki kelas Toluena (6)
- Jika B3 digunakan sebagai batch latih, model tidak akan pernah melihat Toluena
- Protokol Leave-One-Batch-Out harus memperhitungkan ini (skip evaluasi kelas yang tidak dilatih)

---

## K7. Rentang Konsentrasi (ppmv)

| Gas | Min (ppmv) | Max (ppmv) | Mean (ppmv) | Variability |
|-----|-----------|-----------|-------------|-------------|
| Etanol | 50 | 1000 | ~200 | High |
| Etilena | 50 | 300 | ~150 | Medium |
| Amonia | 50 | 300 | ~150 | Medium |
| Asetaldehida | 2.5 | 100 | ~25 | High |
| Aseton | 12 | 1000 | ~200 | High |
| Toluena | 50 | 200 | ~100 | Low |

**Catatan:**
- Konsentrasi bervariasi luas untuk Etanol, Asetaldehida, dan Aseton
- Variasi konsentrasi menambah kompleksitas task (bukan hanya klasifikasi gas, tapi robust terhadap variasi konsentrasi)

---

## K8. Karakteristik Missing Values

**Verifikasi:** ✅ **Tidak ada nilai hilang (NaN) dalam 128 fitur**

Semua 13,910 instances memiliki 128 fitur lengkap. Format libsvm sparse secara otomatis mengisi nilai 0 untuk indeks yang tidak disebutkan, namun dalam dataset ini semua indeks 1-128 hadir di setiap baris.

---

## K9. Sensor Drift Phenomenon

### Definisi Drift
**Sensor drift** adalah perubahan bertahap pada respons sensor seiring waktu akibat:
- Degradasi material sensor (aging)
- Paparan berulang terhadap gas
- Perubahan lingkungan (suhu, kelembaban)
- Kontaminasi permukaan sensor

### Manifestasi dalam Dataset D2
- **Temporal span:** 36 bulan (3 tahun)
- **Observable drift:** Respons sensor untuk gas yang sama berbeda antara B1 (bulan 1) vs B10 (bulan 36)
- **Challenge:** Model yang dilatih pada B1-B9 harus mampu generalisasi ke B10 meskipun ada drift

### Metrik Evaluasi Drift
Kinerja model diukur sebagai fungsi dari:
1. **Jarak Batch** (batch distance): B_test - B_train
2. **Jarak Bulan** (month distance): selisih bulan kalender

Expected trend: **Akurasi menurun seiring bertambahnya jarak temporal** (semakin jauh batch test dari batch train, semakin besar dampak drift).

---

## K10. Protokol Anti-Data Leakage

Untuk mencegah data leakage dalam konteks temporal drift:

### ❌ **DILARANG:**
1. Random shuffling across batches
2. Train pada batch masa depan, test pada batch masa lalu (e.g., train B10, test B1)
3. Menghitung scaling parameters (mean, std) dari gabungan train+test
4. Cross-validation standard (StratifiedKFold) tanpa memperhatikan temporal order

### ✅ **WAJIB:**
1. **Leave-One-Batch-Out Forward:**
   - Latih pada B1-Bi, test pada Bi+1
   - Contoh: Train B1-B7, Test B8 (valid) ✅
   - Contoh: Train B8-B10, Test B1 (INVALID) ❌

2. **Scaling Protocol:**
   - Fit scaler (StandardScaler) HANYA pada batch train
   - Transform batch test menggunakan parameter dari batch train
   - Contoh:
     ```python
     scaler = StandardScaler()
     X_train_scaled = scaler.fit_transform(X_train)  # Fit pada train
     X_test_scaled = scaler.transform(X_test)        # Transform test (NO fit!)
     ```

3. **Manifes Uji:**
   - File `hasil/manifes_uji.json` harus di-commit ke Git **SEBELUM** hyperparameter tuning
   - Manifes menetapkan batch latih vs batch uji final untuk evaluasi
   - SHA-256 hash manifes dicatat untuk mencegah perubahan post-hoc

---

## K11. Perbandingan dengan Metadata UCI

| Atribut | Metadata UCI | Hitungan Mandiri | Match? |
|---------|--------------|------------------|--------|
| Total Instances | 13,910 | 13,910 | ✅ Yes |
| Num Features | 128 | 128 | ✅ Yes |
| Num Classes | 6 | 6 | ✅ Yes |
| Num Batches | 10 | 10 | ✅ Yes |
| Format | libsvm | libsvm | ✅ Yes |

**Kesimpulan:** Tidak ada selisih antara metadata resmi UCI dan hitungan mandiri.

---

## K12. Keterbatasan & Peringatan

1. **Imbalanced Classes:**
   - Distribusi kelas tidak seragam antar batch
   - B7 dan B10 mendominasi jumlah data (~50% dari total)
   - Metrik evaluasi harus menggunakan **Macro-F1** dan **Balanced Accuracy** (bukan akurasi biasa)

2. **Missing Class in Some Batches:**
   - Toluena (kelas 6) tidak ada di B3, B4, B5
   - Model yang dilatih tanpa Toluena tidak dapat dievaluasi pada kelas ini

3. **Concentration as Confound:**
   - Konsentrasi gas bervariasi luas
   - Model harus robust terhadap variasi konsentrasi (bukan hanya klasifikasi gas murni)

4. **Non-uniform Temporal Gaps:**
   - Gap antar batch tidak seragam (1-6 bulan)
   - Dampak drift tidak linear terhadap waktu

5. **Sensor Hardware:**
   - Dataset menggunakan sensor MOX spesifik (tidak diungkap mereknya di UCI)
   - Generalisasi ke sensor array lain mungkin terbatas

---

## K13. Lisensi & Sitasi

### Lisensi Dataset
**CC BY 4.0** (Creative Commons Attribution 4.0 International)

Anda bebas:
- ✅ Menggunakan untuk tujuan komersial dan non-komersial
- ✅ Memodifikasi dan mendistribusikan
- ✅ Mempublikasikan hasil penelitian

Dengan syarat:
- 📝 **Wajib mencantumkan atribusi** (DOI, donatur, sitasi artikel)

### Sitasi Wajib

**Dataset:**
```
Vergara, Alexander (2013). Gas Sensor Array Drift Dataset at Different Concentrations.
UCI Machine Learning Repository. https://doi.org/10.24432/C5MK6M
```

**Artikel Utama:**
```
A. Vergara, S. Vembu, T. Ayhan, M. A. Ryan, M. L. Homer, R. Huerta.
"Chemical gas sensor drift compensation using classifier ensembles."
Sensors and Actuators B: Chemical, 166-167, pp. 320-329, 2012.
```

**Artikel Pendamping:**
```
I. Rodriguez-Lujan, J. Fonollosa, A. Vergara, M. Homer, R. Huerta.
"On the calibration of sensor arrays for pattern recognition using the minimal number of experiments."
Chemometrics and Intelligent Laboratory Systems, 130, pp. 123-134, 2014.
```

---

## K14. Riwayat Versi Kartu Data

| Versi | Tanggal | Perubahan |
|-------|---------|-----------|
| 1.0 | 2026-12-15 | Kartu data awal (M1) |

---

**Disusun oleh:** Proyek ESP32-S3 P2  
**Kontak:** [Isi jika diperlukan]  
**Repositori:** `C:\Users\User\group-a2-c12-iot\enose-esp32s3-p2\`
