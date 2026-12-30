# Aplikasi Inferensi Kebijakan (FOL & PySwip)

Aplikasi antarmuka web berbasis **Streamlit** dan **SWI-Prolog (PySwip)** untuk memodelkan dan menguji validitas argumen kebijakan berbasis *First-Order Logic* (FOL) pada studi kasus **Kemacetan Akibat Konvoi Sound Horeg Rombongan Besan** di ruas **Bundaran Arteri Gempol – Tawangrejo, Pandaan** (`v0_v19`).

**Kelompok 6 - 2C** (073 Khalifah, 081 Nesya, 085 Sahla, 089 Syahid)

---

## Struktur File

| File | Fungsi |
| :--- | :--- |
| `prolog_kb.pl` | *Knowledge Base* eksternal berisi **15 predikat dasar** (aritas > 1), **15 facts** kasus `v0_v19`, dan **8 rules** kausalitas dengan variabel unifikasi. |
| `app_inferensi_kebijakan.py` | Aplikasi GUI Streamlit yang memuat `prolog_kb.pl` melalui `prolog.consult('prolog_kb.pl')`, mengelola state dengan `st.session_state`, menjalankan 8 query wajib serta query kustom, dan menampilkan hasil validitas beserta *binding* variabel. |
| `requirements.txt` | Daftar pustaka Python yang dibutuhkan (`streamlit>=1.35.0`, `pyswip>=0.3.2`, `pandas>=2.0.0`). |

---

## Prasyarat Sistem

1. **Python 3** (64-bit).
2. **SWI-Prolog** (64-bit, sesuai arsitektur Python) dan sudah terdaftar di `PATH` sistem.

Cek apakah SWI-Prolog sudah terpasang dan terbaca di terminal:

```powershell
swipl --version
```

Jika belum terpasang di Windows, instal melalui `winget`:

```powershell
winget install SWI-Prolog.SWI-Prolog
```

*(Setelah instalasi selesai, tutup dan buka ulang terminal/VS Code agar `PATH` terbaru terbaca.)*

---

## Cara Menjalankan

### Dari dalam folder `Aplikasi inferensi/`

```powershell
pip install -r requirements.txt
streamlit run app_inferensi_kebijakan.py
```

### Dari root repositori `EAS_MATDIS_FOL/`

```powershell
pip install -r "Aplikasi inferensi\requirements.txt"
streamlit run "Aplikasi inferensi\app_inferensi_kebijakan.py"
```

Aplikasi akan terbuka secara otomatis di peramban lokal (umumnya pada `http://localhost:8501`).

---

## Daftar Query Pengujian

### 8 Query Wajib

| No | Query | Jenis Inferensi | Hasil yang Diharapkan |
| :-: | :--- | :--- | :--- |
| 1 | `sulit_disalip(X)` | Modus Ponens (Rule 1) | **VALID** (`X = v0_v19`) |
| 2 | `terhambat(X)` | Hypothetical Syllogism 2 Langkah (Rule 1 → 2) | **VALID** (`X = v0_v19`) |
| 3 | `macet(v0_v19)` | **Rantai Inferensi 3 Langkah** (Rule 1 → 2 → 3) | **VALID** (`True`) |
| 4 | `butuh_pengalihan(X)` | Rantai Inferensi 4 Langkah (Rule 1 → 4) | **VALID** (`X = v0_v19`) |
| 5 | `risiko_konflik(X, Y)` | Modus Ponens Konjungsi & Unifikasi 2 Variabel (Rule 5) | **VALID** (`X = v0_v19, Y = v19`) |
| 6 | `kinerja_ruas_menurun(X)` | Rantai + Evaluasi Numerik Max-Flow & Waktu Tempuh (Rule 6) | **VALID** (`X = v0_v19`) |
| 7 | `perlu_dikawal(X)` | Gabungan Risiko Konflik & `penyelenggara(..., rombongan_besan)` (Rule 7) | **VALID** (`X = v0_v19`) |
| 8 | `disarankan_lewat(X, J)` | Rantai 5 Langkah + Unifikasi Jalur Alternatif (Rule 8) | **VALID** (`X = v0_v19, J = jalan_pabrik_es_kasri`) |

### Contoh Query Kustom

- **Uji Kasus Negatif (`False`):** `macet(gempol_tawangrejo)` → **TIDAK VALID** (tidak ada fakta konvoi pada konstanta `gempol_tawangrejo`).
- **Uji Unifikasi Langsung Fakta:** `penyelenggara(K, P)` atau `konvoi_di(K, X)`.

---

## Troubleshooting Singkat

- **`pyswip` gagal memuat SWI-Prolog (`libswipl.dll`):** Pastikan arsitektur Python dan SWI-Prolog sama-sama **64-bit**, serta folder `bin` SWI-Prolog (umumnya `C:\Program Files\swipl\bin`) sudah masuk ke `PATH` sistem.
- **File `prolog_kb.pl` tidak ditemukan:** Pastikan `prolog_kb.pl` berada di folder yang sama dengan `app_inferensi_kebijakan.py`.
