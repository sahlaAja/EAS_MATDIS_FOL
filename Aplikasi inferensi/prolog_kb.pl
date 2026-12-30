% =========================================================
% prolog_kb.pl - Tugas B Modul 8
% Kemacetan akibat konvoi sound horeg
% Bundaran Arteri Gempol - Tawangrejo, Pandaan
% =========================================================

% ---------- FACTS ----------
% Dari Modul 7
laju_konvoi(konvoi_sound_horeg, lambat).
dimensi_truk(truk_sound_horeg, besar).
pengawalan_lalin(v0_v19, tidak_ada).
rekayasa_jalur(v0_v19, tidak_ada).
sosialisasi_jalan(v0_v19, tidak_ada).
iring_iringan(v0_v19, rute_km(11.1), waktu_normal_menit(15)).
kepentingan_pengguna_jalan(v0_v19, koridor(utama_dan_alternatif), status(diabaikan)).
akses_menyalip(v0_v19, koridor(v0, v19), status(terhambat)).
perselisihan_pengguna_jalan(v0_v19, status(terjadi), pemicu(antrean_konvoi)).
kapasitas_jalan(gempol_tawangrejo, max_flow_normal(76), max_flow_gangguan(67)).

% Tambahan Modul 8 (fakta spesifik untuk rantai inferensi)
konvoi_di(konvoi_sound_horeg, v0_v19).
konvoi_membawa(konvoi_sound_horeg, truk_sound_horeg).

% ---------- RULES ----------
% Rule 1: konvoi membawa truk besar -> ruas sulit disalip
sulit_disalip(X) :-
    konvoi_di(K, X),
    konvoi_membawa(K, T),
    dimensi_truk(T, besar).

% Rule 2: sulit disalip dan tanpa rekayasa jalur -> ruas terhambat
terhambat(X) :-
    sulit_disalip(X),
    rekayasa_jalur(X, tidak_ada).

% Rule 3: terhambat dan konvoi lambat -> ruas macet
macet(X) :-
    terhambat(X),
    konvoi_di(K, X),
    laju_konvoi(K, lambat).

% Rule 4: macet dan tanpa pengawalan -> butuh pengalihan jalur
butuh_pengalihan(X) :-
    macet(X),
    pengawalan_lalin(X, tidak_ada).

% Rule 5 (Modul 7): risiko konflik di titik Y pada ruas X
risiko_konflik(X, Y) :-
    perselisihan_pengguna_jalan(X, status(terjadi), pemicu(antrean_konvoi)),
    sosialisasi_jalan(X, tidak_ada),
    akses_menyalip(X, koridor(_, Y), status(terhambat)).
