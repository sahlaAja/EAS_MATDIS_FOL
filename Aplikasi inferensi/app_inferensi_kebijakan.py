# ==============================================================================
# app_inferensi_kebijakan.py
# Aplikasi GUI Streamlit untuk Sistem Inferensi Kebijakan berbasis FOL & PySwip
# ==============================================================================
# Topik       : Analisis Kemacetan Akibat Konvoi Sound Horeg Rombongan Besan
# Lokasi Ruas : Bundaran Arteri Gempol - Tawangrejo, Pandaan (Kode: v0_v19)
# Kelompok    : Kelompok 6 - 2C (073 Khalifah, 081 Nesya, 085 Sahla, 089 Syahid)
#
# Cara Menjalankan:
#   1. Pastikan SWI-Prolog sudah terinstal dan terdaftar di PATH sistem.
#   2. Instal dependensi: pip install -r requirements.txt
#   3. Jalankan perintah: streamlit run app_inferensi_kebijakan.py
# ==============================================================================

import os
import re
from pathlib import Path

import pandas as pd
import streamlit as st
from pyswip import Prolog

# Nama file Knowledge Base eksternal (seluruh Facts dan Rules berada di file .pl)
KB_FILENAME = "prolog_kb.pl"
BASE_DIR = Path(__file__).resolve().parent
KB_PATH = BASE_DIR / KB_FILENAME

# Metadata 8 Query Wajib yang selaras dengan 8 Rules di prolog_kb.pl.
# Query tidak mendefinisikan Facts/Rules baru, melainkan hanya menguji KB eksternal.
WAJIB_QUERIES = [
    {
        "id": 1,
        "nama": "Inferensi 1: Ruas Sulit Disalip (Rule 1)",
        "rule": "sulit_disalip(X)",
        "query": "sulit_disalip(X)",
        "jenis": "Modus Ponens (Langkah 1 Rantai)",
        "tujuan": "Menguji apakah terdapat ruas jalan yang sulit disalip akibat konvoi pembawa truk berdimensi besar.",
    },
    {
        "id": 2,
        "nama": "Inferensi 2: Ruas Terhambat (Rule 2)",
        "rule": "terhambat(X)",
        "query": "terhambat(X)",
        "jenis": "Hypothetical Syllogism (2 Langkah)",
        "tujuan": "Menguji apakah ruas yang sulit disalip dan tidak memiliki rekayasa jalur menjadi terhambat.",
    },
    {
        "id": 3,
        "nama": "Inferensi 3: Ruas Macet - Rantai 3 Langkah (Rule 3)",
        "rule": "macet(X)",
        "query": "macet(v0_v19)",
        "jenis": "Hypothetical Syllogism (Rantai 3 Langkah)",
        "tujuan": "Membuktikan apakah ruas v0_v19 mengalami kemacetan melalui rantai penalaran Rule 1 -> Rule 2 -> Rule 3.",
    },
    {
        "id": 4,
        "nama": "Inferensi 4: Kebutuhan Pengalihan Jalur (Rule 4)",
        "rule": "butuh_pengalihan(X)",
        "query": "butuh_pengalihan(X)",
        "jenis": "Rantai Inferensi 4 Langkah",
        "tujuan": "Mengidentifikasi ruas macet tanpa pengawalan lalu lintas yang memerlukan pengalihan jalur.",
    },
    {
        "id": 5,
        "nama": "Inferensi 5: Risiko Konflik Pengguna Jalan (Rule 5)",
        "rule": "risiko_konflik(X, Y)",
        "query": "risiko_konflik(X, Y)",
        "jenis": "Modus Ponens Konjungsi & Unifikasi 2 Variabel",
        "tujuan": "Menentukan ruas X dan titik simpul Y yang berisiko konflik akibat antrean tanpa sosialisasi.",
    },
    {
        "id": 6,
        "nama": "Inferensi 6: Penurunan Kinerja Ruas (Rule 6)",
        "rule": "kinerja_ruas_menurun(X)",
        "query": "kinerja_ruas_menurun(X)",
        "jenis": "Rantai Inferensi + Evaluasi Numerik (Max-Flow & Waktu)",
        "tujuan": "Menguji apakah kemacetan disertai turunnya max-flow dan naiknya waktu tempuh pada ruas X.",
    },
    {
        "id": 7,
        "nama": "Inferensi 7: Kebutuhan Pengawalan Rombongan Besan (Rule 7)",
        "rule": "perlu_dikawal(X)",
        "query": "perlu_dikawal(X)",
        "jenis": "Gabungan Rule Konflik & Atribut Penyelenggara",
        "tujuan": "Menentukan apakah konvoi rombongan besan pada ruas berisiko konflik tanpa pengawalan wajib dikawal.",
    },
    {
        "id": 8,
        "nama": "Inferensi 8: Rekomendasi Jalur Alternatif (Rule 8)",
        "rule": "disarankan_lewat(X, J)",
        "query": "disarankan_lewat(X, J)",
        "jenis": "Rantai Inferensi 5 Langkah + Unifikasi Jalur Alternatif",
        "tujuan": "Menentukan jalur alternatif J yang disarankan bagi pengguna jalan pada ruas X yang butuh pengalihan.",
    },
]


def init_prolog_kb():
    """Menginisialisasi mesin SWI-Prolog melalui PySwip dan memuat prolog_kb.pl ke session_state."""
    # Memastikan state Streamlit selalu tersimpan rapi di st.session_state tanpa global tak terdefinisi
    if "prolog" not in st.session_state:
        # Pastikan file prolog_kb.pl tersedia sebelum memanggil prolog.consult('prolog_kb.pl')
        if not KB_PATH.exists():
            raise FileNotFoundError(f"File Knowledge Base '{KB_FILENAME}' tidak ditemukan di {BASE_DIR}.")

        # Arahkan working directory ke folder aplikasi agar prolog.consult('prolog_kb.pl') selalu konsisten
        if Path.cwd().resolve() != BASE_DIR:
            os.chdir(BASE_DIR)

        # Inisialisasi instance Prolog dan sinkronkan working_directory SWI-Prolog ke folder aplikasi
        prolog_engine = Prolog()
        list(prolog_engine.query(f"working_directory(_, '{BASE_DIR.as_posix()}')"))
        prolog_engine.consult('prolog_kb.pl')

        # Simpan instance Prolog dan status pemuatan KB ke dalam session_state
        st.session_state.prolog = prolog_engine
        st.session_state.kb_loaded = True

    if "wajib_results" not in st.session_state:
        st.session_state.wajib_results = {}

    if "custom_history" not in st.session_state:
        st.session_state.custom_history = []


def parse_kb_summary(kb_text):
    """Membaca ringkasan jumlah fakta dan daftar 8 rules langsung dari isi file prolog_kb.pl."""
    # Inisialisasi penampung fakta, daftar rule, serta status pelacakan blok rule
    facts = []
    rules = []
    lines = kb_text.splitlines()
    in_rule = False

    # Telusuri setiap baris file .pl untuk memisahkan fakta tunggal dan kepala rule
    for idx, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()

        # Abaikan baris kosong dan baris komentar Prolog
        if not stripped or stripped.startswith("%"):
            continue

        # Jika sedang berada di dalam body rule multi-baris, tunggu hingga tanda titik penutup '.'
        if in_rule:
            if stripped.endswith("."):
                in_rule = False
            continue

        # Deteksi awal definisi rule yang ditandai oleh operator implikasi Prolog ':-'
        if ":-" in stripped:
            head = stripped.split(":-")[0].strip()

            # Ambil komentar deskripsi tepat di atas rule sebagai ringkasan kausalitas
            desc = ""
            for back in range(idx - 2, max(-1, idx - 6), -1):
                prev_line = lines[back].strip()
                if prev_line.startswith("% Rule"):
                    desc = prev_line.lstrip("% ").strip()
                    break

            rules.append({"Rule": head, "Ringkasan Kausalitas": desc or "-"})

            # Tandai masih berada di dalam rule jika body berlanjut ke baris berikutnya
            if not stripped.endswith("."):
                in_rule = True
            continue

        # Catat baris di luar blok rule yang diakhiri '.' sebagai fakta dasar
        if stripped.endswith(".") and re.match(r"^[a-z_]+\(.*\)\.$", stripped):
            facts.append(stripped)

    return facts, rules


def format_bindings(raw_results):
    """Memformat daftar solusi dictionary dari PySwip menjadi teks binding variabel yang rapi."""
    unique_bindings = []
    for item in raw_results:
        if isinstance(item, dict) and item:
            # Susun pasangan Variabel = Nilai secara terurut dan bersih
            pairs = ", ".join(f"{var} = {val}" for var, val in item.items())
            if pairs not in unique_bindings:
                unique_bindings.append(pairs)
    return unique_bindings


def execute_prolog_query(query_str):
    """Menjalankan query ke PySwip dan mengembalikan status VALID/TIDAK VALID serta binding variabel."""
    # Bersihkan spasi berlebih dan titik penutup opsional (karena PySwip tidak memakai '.' di akhir query)
    cleaned_query = query_str.strip().rstrip(".").strip()
    if not cleaned_query:
        return {
            "status": "ERROR",
            "valid": False,
            "summary": "Query kosong. Masukkan query Prolog terlebih dahulu.",
            "bindings": [],
        }

    try:
        # Eksekusi query menggunakan instance Prolog yang tersimpan di st.session_state
        raw_results = list(st.session_state.prolog.query(cleaned_query))
    except Exception as exc:
        # Tangkap error sintaks Prolog atau predikat yang belum didefinisikan
        return {
            "status": "TIDAK VALID (Error Sintaks/Predikat)",
            "valid": False,
            "summary": f"Terjadi kesalahan saat mengeksekusi query Prolog: {exc}",
            "bindings": [],
        }

    # Jika hasil kosong ([]), maka proposisi/query gagal dibuktikan oleh KB
    if not raw_results:
        return {
            "status": "TIDAK VALID",
            "valid": False,
            "summary": "Kesimpulan TIDAK VALID / TIDAK DITEMUKAN (False) berdasarkan fakta & aturan di KB.",
            "bindings": [],
        }

    # Jika hasil tidak kosong, cek apakah terdapat variabel terikat atau hanya proposisi ground (True)
    bindings = format_bindings(raw_results)
    if bindings:
        return {
            "status": "VALID",
            "valid": True,
            "summary": "Kesimpulan VALID. Unifikasi berhasil menemukan binding variabel berikut:",
            "bindings": bindings,
        }

    return {
        "status": "VALID",
        "valid": True,
        "summary": "Kesimpulan VALID. Proposisi terbukti benar (True) oleh Knowledge Base.",
        "bindings": [],
    }


def render_query_result(result):
    """Menampilkan hasil inferensi secara konsisten dan ergonomis di antarmuka Streamlit."""
    if result["valid"]:
        st.success(f"**Status: {result['status']}** — {result['summary']}")
        if result["bindings"]:
            for idx, binding in enumerate(result["bindings"], start=1):
                st.code(f"Solusi {idx}: {binding}", language="text")
    elif result["status"] == "TIDAK VALID":
        st.warning(f"**Status: {result['status']}** — {result['summary']}")
    else:
        st.error(f"**Status: {result['status']}** — {result['summary']}")


def main():
    """Fungsi utama untuk merender keseluruhan halaman aplikasi Streamlit."""
    # Konfigurasi tata letak halaman lebar agar KB dan modul uji mudah dibaca berdampingan
    # Pengaturan ini mengikuti standar antarmuka ergonomis pada spesifikasi EAS
    st.set_page_config(
        page_title="Sistem Inferensi Kebijakan FOL - Rombongan Besan",
        layout="wide",
    )

    # Judul utama sesuai spesifikasi halaman utama aplikasi Streamlit
    # Format judul: Analisis Inferensi Kebijakan Isu [Nama Isu]
    st.title("Analisis Inferensi Kebijakan Isu Kemacetan Konvoi Sound Horeg Rombongan Besan")
    st.caption("Studi Kasus: Ruas Bundaran Arteri Gempol - Tawangrejo, Pandaan (Kode Ruas: v0_v19) | Kelompok 6 - 2C")

    # Inisialisasi mesin Prolog dan baca isi teks file prolog_kb.pl untuk ditampilkan
    try:
        init_prolog_kb()
        kb_text = KB_PATH.read_text(encoding="utf-8")
    except Exception as exc:
        # Hentikan eksekusi aplikasi dengan pesan informatif apabila file KB atau SWI-Prolog gagal dimuat
        st.error(f"Gagal memuat Knowledge Base `{KB_FILENAME}`: {exc}")
        st.info("Pastikan SWI-Prolog terinstal di sistem dan file `prolog_kb.pl` berada di folder yang sama.")
        st.stop()

    # Ekstrak ringkasan fakta dan 8 rules langsung dari file .pl yang sudah dimuat
    facts_list, rules_list = parse_kb_summary(kb_text)

    # Tampilkan indikator Status KB sesuai spesifikasi halaman utama Streamlit
    st.success(f"Status KB: File `{KB_FILENAME}` berhasil dimuat melalui `prolog.consult('prolog_kb.pl')`.")

    # Tampilkan ringkasan kuantitatif KB (Predikat, Fakta, Rules, dan Rantai Penalaran)
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    col_m1.metric("Predikat Dasar", "15 Predikat", "Aritas > 1")
    col_m2.metric("Jumlah Fakta", f"{len(facts_list)} Facts", "Minimal 15")
    col_m3.metric("Jumlah Rules", f"{len(rules_list)} Rules", "Minimal 8")
    col_m4.metric("Rantai Penalaran", "3–5 Langkah", "Rule 1 -> Rule 8")

    st.markdown("---")

    # Bagi tata letak menjadi 2 kolom utama: Ringkasan KB (kiri) dan Modul Uji Inferensi (kanan)
    col_kb, col_uji = st.columns([1.05, 1.35], gap="large")

    with col_kb:
        st.header("Knowledge Base (KB)")

        # Bagian 1: Daftar Ringkas 8 Rules yang digunakan pada Knowledge Base
        # Tabel dibangun dinamis dari hasil pembacaan file prolog_kb.pl
        st.subheader("Daftar 8 Rules Aktif")
        df_rules = pd.DataFrame(rules_list)
        st.dataframe(df_rules, use_container_width=True, hide_index=True)

        # Bagian 2: Penampil isi file prolog_kb.pl agar transparan saat demo/evaluasi
        with st.expander("Lihat Kode Lengkap `prolog_kb.pl`", expanded=False):
            st.code(kb_text, language="prolog")

        # Bagian 3: Ringkasan 3 rekomendasi kebijakan konkret berbasis hasil inferensi KB
        with st.expander("Rekomendasi Kebijakan Berbasis Inferensi", expanded=True):
            st.markdown(
                """
                1. **Rekayasa Jalur & Pembatasan Dimensi Truk (`terhambat`, `macet`):** Melarang truk *sound horeg* berdimensi besar melambat di koridor utama tanpa rekayasa jalur.
                2. **Pengawalan Wajib Rombongan Besan (`perlu_dikawal`):** Mewajibkan pengawalan polisi lalu lintas pada iring-iringan rombongan besan di ruas berisiko konflik.
                3. **Pengalihan Arus & Sosialisasi (`butuh_pengalihan`, `disarankan_lewat`):** Mengalihkan arus kendaraan melalui **Jalan Pabrik Es Kasri** disertai sosialisasi jadwal konvoi.
                """
            )

    with col_uji:
        st.header("Modul Uji Inferensi (8 Query Wajib)")
        st.write("Pilih salah satu inferensi di bawah ini atau jalankan seluruhnya untuk melihat status validitas dan hasil unifikasi variabel.")

        # Tombol praktis untuk menguji seluruh 8 Query Wajib sekaligus (memudahkan evaluasi & tangkapan layar)
        if st.button("Jalankan Semua 8 Query Wajib", type="primary", use_container_width=True):
            for item in WAJIB_QUERIES:
                st.session_state.wajib_results[item["id"]] = execute_prolog_query(item["query"])

        # Tampilkan 8 bagian/tombol jelas untuk masing-masing Query Wajib
        # Setiap expander memuat jenis penalaran, tujuan uji, sintaks query, dan tombol uji
        for item in WAJIB_QUERIES:
            # Buka otomatis Inferensi 3 (Rantai 3 Langkah) sebagai sorotan utama
            is_chain = item["id"] == 3
            with st.expander(item["nama"], expanded=is_chain):
                st.markdown(f"**Jenis Penalaran:** `{item['jenis']}`")
                st.markdown(f"**Tujuan:** {item['tujuan']}")
                st.code(item["query"], language="prolog")

                # Jalankan query individual saat tombol uji ditekan dan simpan ke session_state
                if st.button(f"Uji Inferensi {item['id']}", key=f"btn_wajib_{item['id']}"):
                    st.session_state.wajib_results[item["id"]] = execute_prolog_query(item["query"])

                # Tampilkan hasil jika tombol individual atau tombol jalankan semua pernah ditekan
                if item["id"] in st.session_state.wajib_results:
                    render_query_result(st.session_state.wajib_results[item["id"]])

        st.markdown("---")

        # Bagian Uji Query Kustom (Spesifikasi B.4)
        # Pengguna dapat memasukkan query bebas untuk menguji kasus positif maupun negatif (False)
        st.subheader("Uji Query Kustom")
        st.caption("Contoh uji negatif (False): `macet(gempol_tawangrejo)` | Contoh unifikasi: `konvoi_di(K, X)` atau `penyelenggara(K, P)`")

        custom_query = st.text_input(
            "Masukkan Query Prolog:",
            value="macet(gempol_tawangrejo)",
            placeholder="Contoh: macet(gempol_tawangrejo) atau disarankan_lewat(X, J)",
        )

        # Eksekusi query kustom dan simpan ke riwayat session_state agar tetap tampil saat rerun
        if st.button("Jalankan Query Kustom", key="btn_custom_query"):
            custom_result = execute_prolog_query(custom_query)
            st.session_state.custom_history.insert(0, {"query": custom_query.strip(), "result": custom_result})

        # Tampilkan hasil query kustom terakhir yang dijalankan pengguna
        if st.session_state.custom_history:
            latest = st.session_state.custom_history[0]
            st.markdown(f"**Query Dijalankan:** `{latest['query']}`")
            render_query_result(latest["result"])


# Titik masuk eksekusi utama skrip Streamlit
if __name__ == "__main__":
    main()
