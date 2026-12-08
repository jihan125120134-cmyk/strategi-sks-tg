import matplotlib.pyplot as plt
import numpy as np

class VisualisasiAkademik:
    @staticmethod
    def plot_tren_ips(df_ips, hasil_tren):
        fig, ax = plt.subplots(figsize=(7, 4))

        if df_ips.empty:
            ax.text(0.5, 0.5, "Belum ada data nilai untuk ditampilkan", ha="center", va="center", fontsize=11)
            ax.set_axis_off()
            return fig

        sem = df_ips["semester"].to_numpy()
        ips = df_ips["ips"].to_numpy()

        # Plot garis IPS aktual tiap semester
        ax.plot(sem, ips, marker="o", linewidth=2.5, color="#1f77b4", label="IPS Aktual")

        # Tambahkan label angka di atas titik
        for x_val, y_val in zip(sem, ips):
            ax.annotate(f"{y_val:.2f}", (x_val, y_val), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9, fontweight="bold")

        # Plot garis regresi linear jika data >= 2 semester
        if hasil_tren.get("status") == "sukses":
            slope = hasil_tren["slope"]
            intercept = hasil_tren["intercept"]
            sem_pred = hasil_tren["semester_berikutnya"]
            ips_pred = hasil_tren["prediksi_berikutnya"]

            x_garis = np.append(sem, sem_pred)
            y_garis = np.clip(slope * x_garis + intercept, 0.0, 4.0)

            ax.plot(x_garis, y_garis, linestyle="--", color="#ff7f0e", linewidth=2, label="Garis Tren (Regresi Linear)")
            ax.scatter([sem_pred], [ips_pred], color="#d62728", s=80, zorder=5, label=f"Proyeksi Sem {sem_pred}: {ips_pred:.2f}")
            ax.annotate(f"{ips_pred:.2f}", (sem_pred, ips_pred), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9, color="#d62728", fontweight="bold")

        ax.set_title("Perkembangan IPS & Proyeksi Tren Akademik", fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel("Semester", fontsize=10)
        ax.set_ylabel("Indeks Prestasi Semester (IPS)", fontsize=10)
        ax.set_ylim(0, 4.3)
        ax.set_xticks(np.arange(1, int(np.max(sem)) + 2))
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend(loc="lower right", fontsize=8.5)
        plt.tight_layout()
        return fig

    @staticmethod
    def plot_distribusi_nilai(df_riwayat):
        fig, ax = plt.subplots(figsize=(7, 4))

        urutan_huruf = ["A", "AB", "B", "BC", "C", "D", "E"]
        warna_batang = ["#2ca02c", "#66c2a5", "#1f77b4", "#ffbb78", "#ff7f0e", "#d62728", "#7f7f7f"]

        if df_riwayat.empty:
            total_sks_per_huruf = [0] * len(urutan_huruf)
        else:
            # Ambil nilai terbaik jika ada matkul ulang
            df_terbaik = df_riwayat.sort_values("angka_mutu", ascending=False).drop_duplicates(subset=["kode"])
            grup = df_terbaik.groupby("nilai_huruf")["sks"].sum()
            total_sks_per_huruf = [int(grup.get(huruf, 0)) for huruf in urutan_huruf]

        bars = ax.bar(urutan_huruf, total_sks_per_huruf, color=warna_batang, edgecolor="black", linewidth=0.7)

        for bar in bars:
            tinggi = bar.get_height()
            if tinggi > 0:
                ax.annotate(f"{tinggi} SKS", (bar.get_x() + bar.get_width() / 2, tinggi),
                            textcoords="offset points", xytext=(0, 4), ha="center", fontsize=9, fontweight="bold")

        ax.set_title("Distribusi SKS Berdasarkan Nilai Huruf", fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel("Nilai Huruf", fontsize=10)
        ax.set_ylabel("Jumlah SKS", fontsize=10)
        ax.set_ylim(0, max(total_sks_per_huruf) + 6 if max(total_sks_per_huruf) > 0 else 10)
        ax.grid(axis="y", linestyle=":", alpha=0.6)
        plt.tight_layout()
        return fig