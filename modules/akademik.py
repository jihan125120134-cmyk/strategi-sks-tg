import numpy as np
import pandas as pd

class Mahasiswa:
    # Kamus konversi nilai huruf ke angka mutu
    BOBOT_NILAI = {
        "A": 4.0,
        "AB": 3.5,
        "B": 3.0,
        "BC": 2.5,
        "C": 2.0,
        "D": 1.0,
        "E": 0.0
    }

    def __init__(self, nama, nim, total_sks_lulus=144):
        self.nama = nama
        self.nim = nim
        self.total_sks_lulus = total_sks_lulus
        self.riwayat_matkul = []  # Menyimpan daftar matkul yang sudah diambil

    def tambah_nilai(self, kode, nama_mk, sks, semester, nilai_huruf):
        nilai_huruf = nilai_huruf.upper().strip()
        if nilai_huruf not in self.BOBOT_NILAI:
            raise ValueError(f"Nilai huruf '{nilai_huruf}' tidak valid.")

        angka_mutu = self.BOBOT_NILAI[nilai_huruf]
        self.riwayat_matkul.append({
            "kode": kode,
            "nama": nama_mk,
            "sks": int(sks),
            "semester": int(semester),
            "nilai_huruf": nilai_huruf,
            "angka_mutu": angka_mutu,
            "total_mutu": int(sks) * angka_mutu
        })

    def get_dataframe(self):
        if not self.riwayat_matkul:
            return pd.DataFrame(columns=["kode", "nama", "sks", "semester", "nilai_huruf", "angka_mutu", "total_mutu"])
        return pd.DataFrame(self.riwayat_matkul)

    def hitung_ipk_dan_sks(self):
        if not self.riwayat_matkul:
            return 0.0, 0, 0.0, self.total_sks_lulus

        df = self.get_dataframe()
        # Jika ada matkul yang diulang (kode sama), ambil nilai terbaiknya
        df_terbaik = df.sort_values("angka_mutu", ascending=False).drop_duplicates(subset=["kode"])

        # Operasi vektor NumPy (Perkalian dot antara array SKS dan array angka mutu)
        array_sks = df_terbaik["sks"].to_numpy()
        array_mutu = df_terbaik["angka_mutu"].to_numpy()

        total_sks_ambil = int(np.sum(array_sks))
        total_mutu_ambil = float(np.dot(array_sks, array_mutu))
        ipk = round(total_mutu_ambil / total_sks_ambil, 2) if total_sks_ambil > 0 else 0.0
        sisa_sks = max(0, self.total_sks_lulus - total_sks_ambil)

        return ipk, total_sks_ambil, total_mutu_ambil, sisa_sks

    def hitung_ips_per_semester(self):
        if not self.riwayat_matkul:
            return pd.DataFrame(columns=["semester", "sks_semester", "ips"])

        df = self.get_dataframe()
        hasil_ips = []

        for sem, grup in df.groupby("semester"):
            sks_sem = grup["sks"].to_numpy()
            mutu_sem = grup["angka_mutu"].to_numpy()
            total_sks = int(np.sum(sks_sem))
            ips = round(float(np.dot(sks_sem, mutu_sem)) / total_sks, 2) if total_sks > 0 else 0.0
            hasil_ips.append({
                "semester": int(sem),
                "sks_semester": total_sks,
                "ips": ips
            })

        return pd.DataFrame(hasil_ips).sort_values("semester")