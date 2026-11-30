"""
Intent Classifier Service for Awaaz Saathi.
Loads the trained PyTorch GRU model when available, and falls back to
a deterministic multilingual rule matcher if the model is unavailable.
Never misrepresents fallback classification as deep learning inference.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Literal, Tuple

from app.services.nlp_preprocessor import preprocess_utterance

logger = logging.getLogger("awaaz_saathi.intent")

CONFIDENCE_THRESHOLD = 0.55

INTENTS = [
    "electricity_bill",
    "government_scheme",
    "clinic_appointment",
    "repeat_response",
    "change_language",
    "greeting",
    "unknown_intent",
]


class IntentClassifierService:
    def __init__(self) -> None:
        self.model = None
        self.vocab: Dict[str, int] = {}
        self.intents: List[str] = INTENTS
        self.max_seq_len: int = 16
        self.model_loaded: bool = False
        self._load_gru_model()

    def _load_gru_model(self) -> None:
        artifacts_dir = Path(__file__).resolve().parent.parent / "models" / "artifacts"
        model_path = artifacts_dir / "intent_gru.pt"
        meta_path = artifacts_dir / "intent_meta.json"

        if not model_path.exists() or not meta_path.exists():
            logger.warning("GRU model artifacts not found; using deterministic fallback.")
            self.model_loaded = False
            return

        try:
            import torch
            from app.models.gru_intent import IntentGRUClassifier

            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)

            self.vocab = meta["vocab"]
            self.intents = meta["intents"]
            self.max_seq_len = meta.get("max_seq_len", 16)

            checkpoint = torch.load(model_path, map_location="cpu", weights_only=True)
            model = IntentGRUClassifier(
                vocab_size=checkpoint["vocab_size"],
                embed_dim=checkpoint["embed_dim"],
                hidden_dim=checkpoint["hidden_dim"],
                num_classes=checkpoint["num_classes"],
                pad_idx=self.vocab.get("<pad>", 0),
            )
            model.load_state_dict(checkpoint["model_state_dict"])
            model.eval()
            self.model = model
            self.model_loaded = True
            logger.info("Loaded PyTorch GRU intent classifier successfully.")
        except Exception as exc:
            logger.warning("Failed to load GRU model (%s); using deterministic fallback.", exc)
            self.model = None
            self.model_loaded = False

    def _predict_with_gru(self, tokens: List[str]) -> Tuple[str, float, Dict[str, float]]:
        import torch

        pad_idx = self.vocab.get("<pad>", 0)
        unk_idx = self.vocab.get("<unk>", 1)

        ids = [self.vocab.get(tok, unk_idx) for tok in tokens[: self.max_seq_len]]
        length = max(1, len(ids))
        while len(ids) < self.max_seq_len:
            ids.append(pad_idx)

        input_tensor = torch.tensor([ids], dtype=torch.long)
        length_tensor = torch.tensor([length], dtype=torch.long)

        with torch.no_grad():
            logits = self.model(input_tensor, length_tensor)
            probs = torch.softmax(logits, dim=1).squeeze(0)

        prob_dict = {
            intent: round(float(probs[i].item()), 4)
            for i, intent in enumerate(self.intents)
        }
        best_idx = int(torch.argmax(probs).item())
        return self.intents[best_idx], round(float(probs[best_idx].item()), 4), prob_dict

    def _predict_with_fallback(self, tokens: List[str]) -> Tuple[str, float, Dict[str, float]]:
        token_set = set(tokens)
        scores = {intent: 0.05 for intent in self.intents}

        if token_set & {"electricity", "bill"}:
            scores["electricity_bill"] = 0.88 if "electricity" in token_set and "bill" in token_set else 0.72
        elif token_set & {"government", "scheme", "farmer", "scholarship", "housing"}:
            scores["government_scheme"] = 0.85
        elif token_set & {"clinic", "doctor", "appointment"}:
            scores["clinic_appointment"] = 0.86
        elif token_set & {"repeat"}:
            scores["repeat_response"] = 0.85
        elif token_set & {"language", "punjabi", "hindi", "english"} and (
            "change" in token_set or "language" in token_set
        ):
            scores["change_language"] = 0.84
        elif token_set & {"greeting"}:
            scores["greeting"] = 0.90
        else:
            scores["unknown_intent"] = 0.75

        best_intent = max(scores, key=scores.get)
        total = sum(scores.values())
        norm_probs = {k: round(v / total, 4) for k, v in scores.items()}
        return best_intent, round(scores[best_intent], 4), norm_probs

    def predict(
        self, text: str, force_fallback: bool = False
    ) -> Tuple[str, float, str, str, Literal["gru_model", "deterministic_fallback"], bool, Dict[str, float]]:
        """
        Classify user utterance intent.
        Returns: (intent, confidence, normalized_text, detected_lang, source, needs_clarification, probabilities)
        """
        tokens, normalized_text, detected_lang = preprocess_utterance(text)

        if self.model_loaded and self.model is not None and not force_fallback:
            try:
                intent, confidence, probs = self._predict_with_gru(tokens)
                source: Literal["gru_model", "deterministic_fallback"] = "gru_model"
            except Exception as exc:
                logger.warning("GRU inference error (%s); falling back to deterministic matcher.", exc)
                intent, confidence, probs = self._predict_with_fallback(tokens)
                source = "deterministic_fallback"
        else:
            intent, confidence, probs = self._predict_with_fallback(tokens)
            source = "deterministic_fallback"

        needs_clarification = confidence < CONFIDENCE_THRESHOLD or intent == "unknown_intent"
        return intent, confidence, normalized_text, detected_lang, source, needs_clarification, probs


classifier_service = IntentClassifierService()
