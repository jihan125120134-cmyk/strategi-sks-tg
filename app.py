import streamlit as st
import pandas as pd
from modules.database import DatabaseKurikulum
from modules.akademik import Mahasiswa
from modules.optimizer import AnalisisStrategiSKS
from modules.visualizer import VisualisasiAkademik

# Konfigurasi Halaman Web
st.set_page_config(
    page_title="Strategi SKS & Analisis Akademik TG",
    page_icon="🎓",
    layout="wide"
)

# Inisialisasi Database & Session State
db = DatabaseKurikulum()
df_kurikulum = db.ambil_semua_matkul()

if "daftar_nilai" not in st.session_state:
    st.session_state.daftar_nilai = []

# --- SIDEBAR: Profil & Target Kelulusan ---
with st.sidebar:
    st.header("🎓 Profil & Target Akademik")
    nama_mhs = st.text_input("Nama Mahasiswa", value="Mahasiswa TG")
    nim_mhs = st.text_input("NIM", value="123120001")
    total_sks_lulus = st.number_input("Total SKS Syarat Lulus", min_value=120, max_value=160, value=144)
    target_ipk = st.slider("Target IPK Akhir", min_value=2.50, max_value=4.00, value=3.51, step=0.01)

    st.divider()
    mode_optimasi = st.radio(
        "Mode Simulasi SKS:",
        ["Seluruh Sisa SKS Menuju Lulus", "Rencana SKS Semester Depan"]
    )
    sks_semester_depan = None
    if mode_optimasi == "Rencana SKS Semester Depan":
        sks_semester_depan = st.number_input("Jumlah SKS yang Akan Diambil", min_value=1, max_value=24, value=20)

    if st.button("🗑️ Reset Semua Nilai", use_container_width=True):
        st.session_state.daftar_nilai = []
        st.rerun()

# --- JUDUL UTAMA ---
st.title("📊 Analisis Performa Akademik & Optimasi Strategi SKS")
st.caption("Prodi Teknik Geofisika (Kurikulum 2025) • Kelompok 4 Kelas RTGB")

# --- BAGIAN 1: INPUT MATA KULIAH & NILAI ---
tab_kurikulum, tab_kustom = st.tabs(["📚 Pilih dari Kurikulum TG 2025", "✍️ Input Mata Kuliah Sendiri (Kustom)"])

with tab_kurikulum:
    col1, col2, col3, col4 = st.columns([1.2, 3, 1.2, 1.2])
    with col1:
        pilih_sem = st.selectbox("Filter Semester", sorted(df_kurikulum["semester"].unique()))
    with col2:
        df_filter = df_kurikulum[df_kurikulum["semester"] == pilih_sem]
        opsi_mk = df_filter.apply(lambda r: f"{r['kode']} | {r['nama']} ({r['sks']} SKS - {r['kategori']})", axis=1).tolist()
        mk_terpilih = st.selectbox("Pilih Mata Kuliah", opsi_mk)
    with col3:
        nilai_huruf = st.selectbox("Nilai Huruf", ["A", "AB", "B", "BC", "C", "D", "E"], key="nilai_kur")
    with col4:
        st.write("")
        st.write("")
        if st.button("➕ Tambah MK", use_container_width=True, key="btn_kur"):
            kode_mk = mk_terpilih.split(" | ")[0]
            baris = df_filter[df_filter["kode"] == kode_mk].iloc[0]
            st.session_state.daftar_nilai.append({
                "kode": baris["kode"],
                "nama": baris["nama"],
                "sks": int(baris["sks"]),
                "semester": int(baris["semester"]),
                "nilai_huruf": nilai_huruf
            })
            st.success(f"Ditambahkan: {baris['nama']} ({nilai_huruf})")

with tab_kustom:
    c1, c2, c3, c4, c5 = st.columns([2.5, 1, 1, 1, 1.2])
    with c1:
        nama_kustom = st.text_input("Nama Mata Kuliah", placeholder="Contoh: MBKM Pertukaran Pelajar")
    with c2:
        sks_kustom = st.number_input("SKS", min_value=1, max_value=6, value=3)
    with c3:
        sem_kustom = st.number_input("Semester", min_value=1, max_value=14, value=5)
    with c4:
        nilai_kustom = st.selectbox("Nilai", ["A", "AB", "B", "BC", "C", "D", "E"], key="nilai_kus")
    with c5:
        st.write("")
        st.write("")
        if st.button("➕ Simpan Kustom", use_container_width=True, key="btn_kus"):
            if nama_kustom.strip():
                kode_baru = f"KST-{len(st.session_state.daftar_nilai)+1:03d}"
                st.session_state.daftar_nilai.append({
                    "kode": kode_baru,
                    "nama": nama_kustom.strip(),
                    "sks": int(sks_kustom),
                    "semester": int(sem_kustom),
                    "nilai_huruf": nilai_kustom
                })
                st.success(f"Ditambahkan: {nama_kustom} ({nilai_kustom})")
            else:
                st.warning("Isi nama mata kuliah terlebih dahulu.")

# --- PROSES PERHITUNGAN OOP ---
mhs = Mahasiswa(nama_mhs, nim_mhs, total_sks_lulus)
for item in st.session_state.daftar_nilai:
    mhs.tambah_nilai(item["kode"], item["nama"], item["sks"], item["semester"], item["nilai_huruf"])

ipk, sks_ambil, mutu_ambil, sisa_sks = mhs.hitung_ipk_dan_sks()
df_ips = mhs.hitung_ips_per_semester()
optimizer = AnalisisStrategiSKS(mhs)
hasil_tren = optimizer.analisis_tren_ips()
hasil_opt = optimizer.optimasi_komposisi_sks(target_ipk, sks_semester_depan)

st.divider()

# --- BAGIAN 2: RINGKASAN METRIK UTAMA ---
m1, m2, m3, m4 = st.columns(4)
m1.metric("IPK Saat Ini", f"{ipk:.2f}", delta=f"Target: {target_ipk:.2f}")
m2.metric("SKS Ditempuh", f"{sks_ambil} SKS")
m3.metric("Sisa SKS Lulus", f"{sisa_sks} SKS")
m4.metric(
    "Prediksi IPS Berikutnya",
    f"{hasil_tren['prediksi_berikutnya']:.2f}" if hasil_tren["status"] == "sukses" else "-",
    delta=hasil_tren.get("arah", "Butuh ≥2 sem")
)

# --- BAGIAN 3: HASIL OPTIMASI STRATEGI SKS (SCIPY LINPROG) ---
st.subheader("🎯 Rekomendasi Strategi SKS Optimal (Linear Programming)")
if hasil_opt.get("layak"):
    st.info(hasil_opt["pesan"])
    if "rincian" in hasil_opt:
        rincian = hasil_opt["rincian"]
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Minimal Nilai A (4.0)", f"{rincian['A']} SKS")
        k2.metric("Minimal Nilai AB (3.5)", f"{rincian['AB']} SKS")
        k3.metric("Minimal Nilai B (3.0)", f"{rincian['B']} SKS")
        k4.metric("Minimal Nilai BC (2.5)", f"{rincian['BC']} SKS")
        k5.metric("Minimal Nilai C (2.0)", f"{rincian['C']} SKS")
else:
    st.error(hasil_opt["pesan"])

# --- BAGIAN 4: VISUALISASI GRAFIK ---
st.subheader("📈 Grafik Analisis Performa & Distribusi Nilai")
g1, g2 = st.columns(2)
with g1:
    fig_tren = VisualisasiAkademik.plot_tren_ips(df_ips, hasil_tren)
    st.pyplot(fig_tren)
with g2:
    fig_dist = VisualisasiAkademik.plot_distribusi_nilai(mhs.get_dataframe())
    st.pyplot(fig_dist)

# --- BAGIAN 5: TABEL RIWAYAT NILAI ---
with st.expander("📋 Lihat & Kelola Daftar Mata Kuliah yang Sudah Dimasukkan", expanded=True):
    df_tampil = mhs.get_dataframe()
    if df_tampil.empty:
        st.caption("Belum ada mata kuliah yang ditambahkan. Silakan pilih dari menu di atas.")
    else:
        st.dataframe(df_tampil, use_container_width=True, hide_index=True)