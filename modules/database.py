import sqlite3
import pandas as pd
import os

class DatabaseKurikulum:
    def __init__(self, db_path="data/kurikulum_tg.db"):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._inisialisasi_tabel()

    def _koneksi(self):
        return sqlite3.connect(self.db_path)

    def _inisialisasi_tabel(self):
        conn = self._koneksi()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mata_kuliah (
                kode TEXT PRIMARY KEY,
                nama TEXT NOT NULL,
                sks INTEGER NOT NULL,
                semester INTEGER NOT NULL,
                kategori TEXT NOT NULL
            )
        """)
        cursor.execute("SELECT COUNT(*) FROM mata_kuliah")
        if cursor.fetchone()[0] == 0:
            self._isi_data_awal(cursor)
        conn.commit()
        conn.close()

    def _isi_data_awal(self, cursor):
        data_mk = [
            # SEMESTER 1 (Wajib)
            ("WT25-00001", "Matematika Dasar", 3, 1, "Wajib"),
            ("WT25-00002", "Biologi Dasar", 2, 1, "Wajib"),
            ("WT25-00003", "Fisika Dasar", 3, 1, "Wajib"),
            ("WT25-00004", "Kimia Dasar", 2, 1, "Wajib"),
            ("TG25-11001", "Pengantar Ilmu Kebumian", 2, 1, "Wajib"),
            ("WT25-00005", "Praktikum Biologi Dasar", 1, 1, "Wajib"),
            ("WT25-00006", "Praktikum Kimia Dasar", 1, 1, "Wajib"),
            ("WU25-00002", "Pancasila", 2, 1, "Wajib"),
            ("WU25-00004", "Agama", 2, 1, "Wajib"),
            ("WI25-00004", "Pengenalan Komputasi", 2, 1, "Wajib"),

            # SEMESTER 2 (Wajib)
            ("TG25-12001", "Fisika Dasar: Termodinamika dan Gelombang", 3, 2, "Wajib"),
            ("TG25-12002", "Fisika Dasar: Listrik dan Magnet", 3, 2, "Wajib"),
            ("TG25-12003", "Fisika Matematika I", 3, 2, "Wajib"),
            ("TG25-12004", "Geologi Fisik", 3, 2, "Wajib"),
            ("WI25-00001", "Transformasi Berkelanjutan Sumatra", 2, 2, "Wajib"),
            ("WI25-00002", "Dasar Teknologi Digital", 2, 2, "Wajib"),
            ("WI25-00003", "Bahasa Inggris Interdisipliner", 2, 2, "Wajib"),

            # SEMESTER 3 (Wajib)
            ("TG25-21001", "Fisika Matematika 2", 3, 3, "Wajib"),
            ("TG25-21002", "Teknik Pemrograman", 3, 3, "Wajib"),
            ("TG25-21003", "Petrofisika", 3, 3, "Wajib"),
            ("TG25-21004", "Instrumentasi Geofisika", 3, 3, "Wajib"),
            ("TG25-21005", "Mineralogi dan Petrologi", 3, 3, "Wajib"),
            ("TG25-21006", "Sedimentologi dan Stratigrafi", 3, 3, "Wajib"),
            ("WI25-00005", "Pola Hidup Sehat dan Kebugaran Fisik", 2, 3, "Wajib"),

            # SEMESTER 4 (Wajib)
            ("TG25-22001", "Gelombang dalam Geofisika", 3, 4, "Wajib"),
            ("TG25-22002", "Teori Medan dan Potensial", 3, 4, "Wajib"),
            ("TG25-22003", "Termodinamika Kerak Bumi dan Fluida", 3, 4, "Wajib"),
            ("TG25-22004", "Geomekanika", 2, 4, "Wajib"),
            ("TG25-22005", "Analisis Data Geofisika", 3, 4, "Wajib"),
            ("TG25-22006", "Geofisika Komputasi", 3, 4, "Wajib"),
            ("TG25-22007", "Geologi Struktur", 2, 4, "Wajib"),
            ("TG25-22008", "Praktikum Geologi Struktur", 1, 4, "Wajib"),

            # SEMESTER 5 (Wajib)
            ("WU25-00001", "Bahasa Indonesia", 2, 5, "Wajib"),
            ("WU25-00003", "Kewarganegaraan", 2, 5, "Wajib"),
            ("TG25-31001", "Geodinamika", 2, 5, "Wajib"),
            ("TG25-31002", "Seismologi", 3, 5, "Wajib"),
            ("TG25-31003", "Metode Seismik", 3, 5, "Wajib"),
            ("TG25-31004", "Metode Geolistrik dan Elektromagnetik", 3, 5, "Wajib"),
            ("TG25-31005", "Metode Gaya Berat dan Magnetik", 3, 5, "Wajib"),
            ("WI25-00007", "Karir, Etika, dan Kewirausahaan", 2, 5, "Wajib"),

            # SEMESTER 6 (Wajib)
            ("TG25-30001", "Metode Penelitian", 2, 6, "Wajib"),
            ("TG25-32004", "Machine Learning dalam Geofisika", 2, 6, "Wajib"),
            ("TG25-32001", "Teknik Survei dan Pemetaan Geofisika", 3, 6, "Wajib"),
            ("TG25-32002", "Inversi Geofisika", 3, 6, "Wajib"),
            ("TG25-32003", "Geostatistika", 3, 6, "Wajib"),

            # SEMESTER 7 & 8 (Wajib)
            ("WI25-00006", "Kuliah Kerja Nyata", 2, 7, "Wajib"),
            ("TG25-40003", "Studium Generale", 1, 7, "Wajib"),
            ("TG25-40001", "Kerja Praktik", 3, 7, "Wajib"),
            ("TG25-41001", "Kerja Lapangan", 4, 7, "Wajib"),
            ("TG25-40002", "Tugas Akhir", 5, 8, "Wajib"),

            # MATA KULIAH PILIHAN (Umum & KK)
            ("TG25-30002", "Etika Profesi", 2, 5, "Pilihan Umum"),
            ("TG25-30011", "Geofisika Kontemporer", 2, 5, "Pilihan Umum"),
            ("TG25-30012", "Geofisika Ekonomi dan Manajemen", 2, 5, "Pilihan Umum"),
            ("TG25-30013", "Manajemen Teknologi Geofisika", 2, 5, "Pilihan Umum"),
            ("TG25-30014", "Kewirausahaan Geofisika", 2, 5, "Pilihan Umum"),
            ("TG25-30015", "Gelombang Permukaan", 2, 5, "Pilihan Umum"),
            ("TG25-30016", "Vulkanologi", 3, 5, "Pilihan Umum"),
            ("TG25-30017", "Sistem Elektronika dalam Geofisika", 3, 5, "Pilihan Umum"),
            ("TG25-30018", "Coding dan Pemrograman Geofisika", 3, 5, "Pilihan Umum"),
            ("TG25-32011", "Geofisika Lubang Bor", 3, 6, "Pilihan Umum"),
            ("TG25-32012", "Geotomografi", 3, 6, "Pilihan Umum"),
            ("TG25-32013", "Desain dan Analisis Geofisika", 3, 6, "Pilihan Umum"),
            ("TG25-32014", "Geolistrik Terapan", 2, 6, "Pilihan Umum"),
            ("TG25-32015", "Elektromagnetik Terapan", 2, 6, "Pilihan Umum"),
            ("TG25-32016", "Akuisisi dan Pengolahan Data Seismik Refleksi", 3, 6, "Pilihan Umum"),
            ("TG25-40011", "Kapita Selekta Geofisika", 3, 7, "Pilihan Umum"),
            ("TG25-40012", "Topik Khusus Geofisika", 3, 7, "Pilihan Umum"),
            ("TG25-40013", "Seismic Imaging", 3, 7, "Pilihan Umum"),
            ("TG25-40014", "Deep Learning dalam Geofisika", 3, 7, "Pilihan Umum"),
            ("TG25-40015", "Simulasi Numerik Gelombang Seismik", 3, 7, "Pilihan Umum"),
            ("TG25-40016", "Sistem Kontrol Instrumentasi Geofisika", 3, 7, "Pilihan Umum"),
            ("TG25-32101", "Eksplorasi Geofisika di Sumatra", 3, 6, "Pilihan KK SDA"),
            ("TG25-32102", "Geofisika Migas", 3, 6, "Pilihan KK SDA"),
            ("TG25-40101", "Interpretasi Seismik Kuantitatif", 3, 7, "Pilihan KK SDA"),
            ("TG25-40102", "Geomekanika Reservoir", 3, 7, "Pilihan KK SDA"),
            ("TG25-40103", "Geofisika Geotermal", 3, 7, "Pilihan KK SDA"),
            ("TG25-41103", "Seismologi Migas", 3, 7, "Pilihan KK SDA"),
            ("TG25-41101", "Seismik Stratigrafi", 3, 7, "Pilihan KK SDA"),
            ("TG25-41102", "Fisika Batuan", 3, 7, "Pilihan KK SDA"),
            ("TG25-42101", "Geofisika Eksplorasi Mineral dan Air Tanah", 3, 8, "Pilihan KK SDA"),
            ("TG25-42102", "Interpretasi Seismik Refleksi", 3, 8, "Pilihan KK SDA"),
            ("TG25-42103", "Seismik Atribut", 3, 8, "Pilihan KK SDA"),
            ("TG25-32201", "Geofisika Teknik dan Lingkungan Sumatra", 2, 6, "Pilihan KK Lingkungan"),
            ("TG25-32202", "Geofisika Gunung Api", 3, 6, "Pilihan KK Lingkungan"),
            ("TG25-40201", "Mekanika Gempa Bumi dan Patahan Sumatra", 3, 7, "Pilihan KK Lingkungan"),
            ("TG25-40202", "Kebencanaan Sumatra", 3, 7, "Pilihan KK Lingkungan"),
            ("TG25-41203", "Geowisata", 2, 7, "Pilihan KK Lingkungan"),
            ("TG25-41201", "Geodinamika Selat Sunda", 3, 7, "Pilihan KK Lingkungan"),
            ("TG25-41202", "Geofisika Geoteknik", 3, 7, "Pilihan KK Lingkungan"),
            ("TG25-41204", "Geofisika Perkotaan", 2, 7, "Pilihan KK Lingkungan"),
            ("TG25-42202", "Seismologi Teknik", 3, 8, "Pilihan KK Lingkungan"),
            ("TG25-42203", "Agro-Geofisika", 3, 8, "Pilihan KK Lingkungan"),
            ("TG25-42204", "Hidro-Geofisika", 3, 8, "Pilihan KK Lingkungan"),
        ]
        cursor.executemany(
            "INSERT INTO mata_kuliah VALUES (?, ?, ?, ?, ?)", data_mk
        )

    def ambil_semua_matkul(self):
        conn = self._koneksi()
        df = pd.read_sql_query("SELECT * FROM mata_kuliah ORDER BY semester, kode", conn)
        conn.close()
        return df

    def tambah_matkul_baru(self, kode, nama, sks, semester, kategori="Kustom"):
        conn = self._koneksi()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO mata_kuliah VALUES (?, ?, ?, ?, ?)",
            (kode, nama, sks, semester, kategori)
        )
        conn.commit()
        conn.close()