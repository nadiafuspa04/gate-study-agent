import json
import os
import pandas as pd

MAPPING_SUBTOPIK = {
    "Algorithms": "Programming and Data Structure",
    "Data Structures": "Programming and Data Structure",
    "DBMS": "Programming and Data Structure",
    "Operating Systems": "Operating System",
    "Discrete Mathematics": "Mathematics",
    "Engineering Mathematics": "Mathematics",
    "Compiler Design": "Theory of Computation",
}


class BankSoalGate:
    def __init__(self, path_utama="data/questions-data-new.csv", path_sub="data/questions-data-subtopics.csv"):
        df1 = pd.read_csv(path_utama).rename(columns={"question": "text", "topic": "label"})
        df1["subtopic"] = df1["label"]

        df2 = pd.read_csv(path_sub)
        df2["subtopic"] = df2["label"]
        df2["label"] = df2["label"].replace(MAPPING_SUBTOPIK)

        gabungan = pd.concat([df1[["text", "label", "subtopic"]], df2[["text", "label", "subtopic"]]], ignore_index=True)
        gabungan["text"] = gabungan["text"].astype(str).str.strip()
        self.df = gabungan.drop_duplicates("text").reset_index(drop=True)

    def cari_soal(self, topik: str, jumlah: int = 2) -> dict:
        kata_kunci = topik.strip().lower()
        hasil = self.df[
            (self.df["subtopic"].str.lower() == kata_kunci) |
            (self.df["label"].str.lower() == kata_kunci)
        ]

        if hasil.empty:
            return {
                "status": "tidak_ditemukan",
                "daftar_topik": sorted(self.df["subtopic"].unique().tolist())
            }

        jumlah_valid = max(1, min(jumlah, 5))
        sampel = hasil.sample(n=min(jumlah_valid, len(hasil)))
        return {
            "status": "sukses",
            "topik": topik,
            "soal": sampel[["text", "subtopic"]].to_dict(orient="records")
        }


def catat_riwayat(topik: str, catatan: str, file_log: str = "riwayat_belajar.json") -> dict:
    data = []
    if os.path.exists(file_log):
        with open(file_log, "r", encoding="utf-8") as f:
            data = json.load(f)

    data.append({"topik": topik, "catatan": catatan})
    with open(file_log, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return {"status": "tersimpan", "jumlah_catatan": len(data)}
