% ==============================================================================
% prolog_kb.pl - Knowledge Base Tugas Besar EAS Matematika Diskrit (FOL)
% ==============================================================================
% Topik       : Sistem Inferensi Kebijakan dengan First-Order Logic (FOL)
% Judul Kasus : Kemacetan Akibat Konvoi Sound Horeg Rombongan Besan
% Lokasi Ruas : Bundaran Arteri Gempol - Tawangrejo, Pandaan (Kode: v0_v19)
% Kelompok    : Kelompok 6 - 2C (073 Khalifah, 081 Nesya, 085 Sahla, 089 Syahid)
% ==============================================================================
%
% Konvensi Penamaan (Naming Convention):
%   - Predikat & Konstanta : huruf kecil (snake_case), contoh: v0_v19, lambat
%   - Variabel Logika      : huruf kapital, contoh: X, Y, K, T, J, N, G, TN, TG
%   - Kuantor Universal    : bersifat implisit pada setiap variabel di Rules
%
% Daftar 15 Predikat Dasar (Semua Beraritas > 1):
%   1.  laju_konvoi/2                - Kecepatan laju konvoi
%   2.  dimensi_truk/2               - Ukuran dimensi truk pengangkut
%   3.  pengawalan_lalin/2           - Status pengawalan lalu lintas pada ruas
%   4.  rekayasa_jalur/2             - Status rekayasa jalur pada ruas
%   5.  sosialisasi_jalan/2          - Status sosialisasi ke pengguna jalan
%   6.  iring_iringan/3              - Rute jarak (km) dan waktu tempuh normal
%   7.  kepentingan_pengguna_jalan/3 - Status kepentingan pengguna jalan lain
%   8.  akses_menyalip/3             - Kondisi akses menyalip pada koridor
%   9.  perselisihan_pengguna_jalan/3- Kondisi perselisihan dan pemicunya
%   10. kapasitas_jalan/3            - Nilai max-flow normal vs saat gangguan
%   11. konvoi_di/2                  - Relasi lokasi konvoi berada di suatu ruas
%   12. konvoi_membawa/2             - Relasi konvoi membawa kendaraan/truk
%   13. jalur_alternatif/2           - Jalur pengganti yang tersedia untuk ruas
%   14. penyelenggara/2              - Pihak penyelenggara kegiatan konvoi
%   15. waktu_tempuh/3               - Perbandingan waktu tempuh normal & gangguan
% ==============================================================================


% ==============================================================================
% BAGIAN 1: FACTS (15 Fakta Dasar Kasus v0_v19)
% ==============================================================================
% Seluruh fakta berikut merepresentasikan kondisi awal, aktor spesifik,
% parameter kapasitas (max-flow), serta waktu tempuh pada ruas v0_v19.

% --- Fakta Kondisi Konvoi & Kendaraan ---
% Konvoi pengiring sound horeg melaju lambat dengan truk berdimensi besar.
laju_konvoi(konvoi_sound_horeg, lambat).
dimensi_truk(truk_sound_horeg, besar).
konvoi_di(konvoi_sound_horeg, v0_v19).
konvoi_membawa(konvoi_sound_horeg, truk_sound_horeg).

% Fakta penyelenggara menegaskan keterkaitan langsung dengan tema rombongan besan.
penyelenggara(konvoi_sound_horeg, rombongan_besan).

% --- Fakta Manajemen Lalu Lintas di Ruas v0_v19 ---
% Tidak terdapat pengawalan, rekayasa jalur, maupun sosialisasi kepada warga.
pengawalan_lalin(v0_v19, tidak_ada).
rekayasa_jalur(v0_v19, tidak_ada).
sosialisasi_jalan(v0_v19, tidak_ada).

% --- Fakta Dampak Lalu Lintas & Interaksi Pengguna Jalan ---
% Iring-iringan menempuh rute 11.1 km (waktu normal 15 menit), namun akses
% menyalip terhambat dan memicu perselisihan antar-pengguna jalan.
iring_iringan(v0_v19, rute_km(11.1), waktu_normal_menit(15)).
kepentingan_pengguna_jalan(v0_v19, koridor(utama_dan_alternatif), status(diabaikan)).
akses_menyalip(v0_v19, koridor(v0, v19), status(terhambat)).
perselisihan_pengguna_jalan(v0_v19, status(terjadi), pemicu(antrean_konvoi)).

% --- Fakta Kinerja Ruas (Max-Flow & Waktu Tempuh) serta Jalur Alternatif ---
% Kapasitas max-flow turun dari 76 ke 67; waktu tempuh naik dari 15 ke 22 menit.
% Jalur alternatif yang tersedia adalah Jalan Pabrik Es Kasri.
kapasitas_jalan(v0_v19, max_flow_normal(76), max_flow_gangguan(67)).
waktu_tempuh(v0_v19, normal(15), gangguan(22)).
jalur_alternatif(v0_v19, jalan_pabrik_es_kasri).


% ==============================================================================
% BAGIAN 2: RULES (8 Aturan Inferensi Kausalitas dengan Variabel FOL)
% ==============================================================================
% Rule 1 -> Rule 2 -> Rule 3 membentuk Rantai Inferensi 3 Langkah utama,
% yang kemudian diperluas ke analisis pengalihan jalur, konflik, kinerja ruas,
% kebutuhan pengawalan rombongan besan, serta saran jalur alternatif.

% Rule 1: Konvoi membawa truk besar pada ruas X -> ruas X sulit disalip.
% FOL: ∀X ∀K ∀T ((konvoi_di(K, X) ∧ konvoi_membawa(K, T) ∧ dimensi_truk(T, besar)) -> sulit_disalip(X))
sulit_disalip(X) :-
    konvoi_di(K, X),
    konvoi_membawa(K, T),
    dimensi_truk(T, besar).

% Rule 2: Ruas X sulit disalip dan tanpa rekayasa jalur -> ruas X terhambat.
% FOL: ∀X ((sulit_disalip(X) ∧ rekayasa_jalur(X, tidak_ada)) -> terhambat(X))
terhambat(X) :-
    sulit_disalip(X),
    rekayasa_jalur(X, tidak_ada).

% Rule 3: Ruas X terhambat dan dilalui konvoi lambat -> ruas X macet.
% FOL: ∀X ∀K ((terhambat(X) ∧ konvoi_di(K, X) ∧ laju_konvoi(K, lambat)) -> macet(X))
% Catatan: Akhir dari Rantai Inferensi 3 Langkah (Rule 1 -> Rule 2 -> Rule 3).
macet(X) :-
    terhambat(X),
    konvoi_di(K, X),
    laju_konvoi(K, lambat).

% Rule 4: Ruas X macet dan tanpa pengawalan lalu lintas -> butuh pengalihan jalur.
% FOL: ∀X ((macet(X) ∧ pengawalan_lalin(X, tidak_ada)) -> butuh_pengalihan(X))
% Catatan: Membentuk rantai 4 langkah dari kondisi awal konvoi truk besar.
butuh_pengalihan(X) :-
    macet(X),
    pengawalan_lalin(X, tidak_ada).

% Rule 5: Perselisihan akibat antrean + tanpa sosialisasi + akses terhambat di titik Y -> risiko konflik.
% FOL: ∀X ∀Y ∀Z ((perselisihan_pengguna_jalan(X, status(terjadi), pemicu(antrean_konvoi)) ∧
%                 sosialisasi_jalan(X, tidak_ada) ∧
%                 akses_menyalip(X, koridor(Z, Y), status(terhambat))) -> risiko_konflik(X, Y))
risiko_konflik(X, Y) :-
    perselisihan_pengguna_jalan(X, status(terjadi), pemicu(antrean_konvoi)),
    sosialisasi_jalan(X, tidak_ada),
    akses_menyalip(X, koridor(_, Y), status(terhambat)).

% Rule 6: Ruas X macet disertai penurunan kapasitas (G < N) dan kenaikan waktu tempuh (TG > TN)
%         menandakan kinerja ruas menurun.
% FOL: ∀X ∀N ∀G ∀TN ∀TG ((macet(X) ∧ kapasitas_jalan(X, max_flow_normal(N), max_flow_gangguan(G)) ∧
%                         (G < N) ∧ waktu_tempuh(X, normal(TN), gangguan(TG)) ∧ (TG > TN)) ->
%                         kinerja_ruas_menurun(X))
kinerja_ruas_menurun(X) :-
    macet(X),
    kapasitas_jalan(X, max_flow_normal(N), max_flow_gangguan(G)),
    G < N,
    waktu_tempuh(X, normal(TN), gangguan(TG)),
    TG > TN.

% Rule 7: Ruas X berisiko konflik dan dilalui konvoi rombongan besan tanpa pengawalan -> perlu dikawal.
% FOL: ∀X ∀Y ∀K ((risiko_konflik(X, Y) ∧ konvoi_di(K, X) ∧
%                 penyelenggara(K, rombongan_besan) ∧ pengawalan_lalin(X, tidak_ada)) ->
%                 perlu_dikawal(X))
perlu_dikawal(X) :-
    risiko_konflik(X, _),
    konvoi_di(K, X),
    penyelenggara(K, rombongan_besan),
    pengawalan_lalin(X, tidak_ada).

% Rule 8: Ruas X butuh pengalihan dan memiliki jalur alternatif J -> disarankan lewat J.
% FOL: ∀X ∀J ((butuh_pengalihan(X) ∧ jalur_alternatif(X, J)) -> disarankan_lewat(X, J))
disarankan_lewat(X, J) :-
    butuh_pengalihan(X),
    jalur_alternatif(X, J).


% ==============================================================================
% PANDUAN 8 QUERY WAJIB (Untuk Pengujian di PySWIP atau SWI-Prolog)
% ==============================================================================
% 1. sulit_disalip(X).         -> X = v0_v19
% 2. terhambat(X).             -> X = v0_v19
% 3. macet(v0_v19).            -> true (Uji Rantai 3 Langkah)
% 4. butuh_pengalihan(X).      -> X = v0_v19
% 5. risiko_konflik(X, Y).     -> X = v0_v19, Y = v19
% 6. kinerja_ruas_menurun(X).  -> X = v0_v19
% 7. perlu_dikawal(X).         -> X = v0_v19
% 8. disarankan_lewat(X, J).   -> X = v0_v19, J = jalan_pabrik_es_kasri
% Contoh Query Kustom Negatif (False):
%    macet(gempol_tawangrejo). -> false (tidak ada fakta konvoi pada konstanta tersebut)
% ==============================================================================
