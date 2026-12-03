from pathlib import Path
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
from guard.config import MODEL_DIR


class BertGuard:
    def __init__(self, model_dir: Path | str = MODEL_DIR, threshold: float = 0.5, max_length: int = 512,
                 device: str | None = None):
        self.threshold = threshold
        self.max_length = max_length
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(str(model_dir))
        self.model = AutoModelForSequenceClassification.from_pretrained(str(model_dir)).to(self.device)
        self.model.eval()

    def predict_batch(self, texts: list[str], batch_size: int = 32) -> tuple[list[int], list[float]]:
        if not texts:
            return [], []
        all_preds = []
        all_probs = []
        for itm in range(0, len(texts), batch_size):
            batch_texts = texts[itm:itm + batch_size]
            inputs = self.tokenizer(
                batch_texts,
                padding=True,
                truncation=True,
                max_length=self.max_length,
                return_tensors='pt'
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            with torch.no_grad():
                output = self.model(**inputs).logits
                probs = torch.softmax(output, dim=1)[:, 1].cpu().tolist()
                preds = [1 if p >= self.threshold else 0 for p in probs]
                all_preds.extend(preds)
                all_probs.extend(probs)
        return all_preds, all_probs

    def predict(self, text: str) -> tuple[int, float]:
        preds, probs = self.predict_batch([text], batch_size=1)
        return preds[0], probs[0]
