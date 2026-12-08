import numpy as np
from scipy.stats import linregress
from scipy.optimize import linprog

class AnalisisStrategiSKS:
    def __init__(self, mahasiswa):
        self.mhs = mahasiswa

    def analisis_tren_ips(self):
        df_ips = self.mhs.hitung_ips_per_semester()
        if len(df_ips) < 2:
            return {
                "status": "kurang_data",
                "pesan": "Minimal butuh data 2 semester untuk membaca garis tren IPS.",
                "slope": 0.0,
                "intercept": 0.0,
                "prediksi_berikutnya": df_ips["ips"].iloc[0] if len(df_ips) == 1 else 0.0
            }

        x = df_ips["semester"].to_numpy()
        y = df_ips["ips"].to_numpy()

        # Regresi linear menggunakan SciPy
        slope, intercept, r_value, p_value, std_err = linregress(x, y)
        sem_berikutnya = int(np.max(x)) + 1
        prediksi = float(np.clip(slope * sem_berikutnya + intercept, 0.0, 4.0))

        if slope > 0.03:
            arah = "Meningkat Positif"
        elif slope < -0.03:
            arah = "Menurun (Perlu Evaluasi)"
        else:
            arah = "Stabil"

        return {
            "status": "sukses",
            "arah": arah,
            "slope": round(float(slope), 4),
            "intercept": round(float(intercept), 4),
            "r_squared": round(float(r_value ** 2), 3),
            "semester_berikutnya": sem_berikutnya,
            "prediksi_berikutnya": round(prediksi, 2)
        }

    def optimasi_komposisi_sks(self, target_ipk, sks_rencana=None):
        ipk_saat_ini, sks_ambil, mutu_ambil, sisa_sks_lulus = self.mhs.hitung_ipk_dan_sks()

        # Jika sks_rencana tidak diisi, otomatis pakai seluruh sisa SKS menuju kelulusan (144 SKS)
        sks_target_hitung = int(sks_rencana) if sks_rencana is not None else sisa_sks_lulus

        if sks_target_hitung <= 0:
            return {
                "layak": ipk_saat_ini >= target_ipk,
                "pesan": "Tidak ada sisa SKS yang perlu direncanakan."
            }

        total_sks_akhir = sks_ambil + sks_target_hitung
        mutu_dibutuhkan = (target_ipk * total_sks_akhir) - mutu_ambil

        # Cek batas maksimal (jika dapat A=4.0 di semua SKS rencana)
        mutu_maksimal = 4.0 * sks_target_hitung
        if mutu_dibutuhkan > mutu_maksimal + 1e-6:
            ipk_maks_mungkin = round((mutu_ambil + mutu_maksimal) / total_sks_akhir, 2)
            return {
                "layak": False,
                "pesan": f"Target IPK {target_ipk:.2f} tidak terkejar pada {sks_target_hitung} SKS ini. IPK maksimal yang mungkin dicapai adalah {ipk_maks_mungkin:.2f} (jika seluruhnya A).",
                "ipk_maksimal": ipk_maks_mungkin
            }

        if mutu_dibutuhkan <= 0:
            return {
                "layak": True,
                "pesan": f"Target IPK {target_ipk:.2f} sudah terlampaui bahkan dengan nilai minimum.",
                "sks_rencana": sks_target_hitung,
                "rincian": {"A": 0, "AB": 0, "B": 0, "BC": 0, "C": sks_target_hitung}
            }

        # Linear Programming (SciPy linprog):
        # Variabel x = [SKS_A, SKS_AB, SKS_B, SKS_BC, SKS_C]
        # Fungsi objektif: meminimalkan beban mengejar nilai tinggi (bobot penalti lebih besar di A & AB)
        c = [5, 4, 3, 2, 1]

        # Kendala pertidaksamaan: -(4.0*x_A + 3.5*x_AB + 3.0*x_B + 2.5*x_BC + 2.0*x_C) <= -mutu_dibutuhkan
        A_ub = [[-4.0, -3.5, -3.0, -2.5, -2.0]]
        b_ub = [-mutu_dibutuhkan]

        # Kendala persamaan: x_A + x_AB + x_B + x_BC + x_C == sks_target_hitung
        A_eq = [[1, 1, 1, 1, 1]]
        b_eq = [sks_target_hitung]

        # Batas tiap variabel: 0 <= x_i <= sks_target_hitung
        bounds = [(0, sks_target_hitung) for _ in range(5)]

        hasil = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")

        if not hasil.success:
            return {
                "layak": False,
                "pesan": "Gagal menemukan kombinasi SKS optimal."
            }

        # Pembulatan rapi ke bilangan bulat SKS
        sks_solusi = np.round(hasil.x).astype(int)
        selisih = sks_target_hitung - int(np.sum(sks_solusi))
        if selisih != 0:
            idx_utama = int(np.argmax(sks_solusi))
            sks_solusi[idx_utama] += selisih

        label_nilai = ["A", "AB", "B", "BC", "C"]
        rincian = {label_nilai[i]: int(sks_solusi[i]) for i in range(5)}

        return {
            "layak": True,
            "pesan": f"Strategi paling ringan untuk mencapai target IPK {target_ipk:.2f} pada {sks_target_hitung} SKS berikutnya:",
            "sks_rencana": sks_target_hitung,
            "rincian": rincian
        }