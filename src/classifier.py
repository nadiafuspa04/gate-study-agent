import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_PATH = "model_gate_bert"


class GateClassifier:
    def __init__(self, model_dir: str = MODEL_PATH):
        self.tokenizer = AutoTokenizer.from_pretrained(model_dir)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_dir)
        self.model.eval()

    def prediksi(self, teks_soal: str, top_k: int = 3) -> dict:
        inputs = self.tokenizer(
            teks_soal,
            return_tensors="pt",
            truncation=True,
            max_length=256
        )
        with torch.no_grad():
            logits = self.model(**inputs).logits

        probs = torch.softmax(logits, dim=-1)[0]
        skor_top, idx_top = torch.topk(probs, k=top_k)

        kandidat = []
        for skor, idx in zip(skor_top, idx_top):
            nama_topik = self.model.config.id2label[idx.item()]
            kandidat.append({
                "topik": nama_topik,
                "confidence": round(skor.item() * 100, 2)
            })

        utama = kandidat[0]
        return {
            "topik_utama": utama["topik"],
            "confidence": utama["confidence"],
            "kandidat": kandidat,
            "status": "yakin" if utama["confidence"] >= 50.0 else "kurang_yakin"
        }