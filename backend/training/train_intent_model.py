"""
Training & Evaluation Script for Awaaz Saathi GRU Intent Classifier.
Loads dataset.json, preprocesses multilingual utterances, builds vocabulary,
trains IntentGRUClassifier with CrossEntropyLoss, computes Confusion Matrix &
Classification Report on a stratified 20% validation split, and saves weights + vocab.
"""

import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.models.gru_intent import IntentGRUClassifier
from app.services.nlp_preprocessor import preprocess_utterance

PAD_TOKEN = "<pad>"
UNK_TOKEN = "<unk>"
MAX_SEQ_LEN = 16


class IntentDataset(Dataset):
    def __init__(self, samples: List[Tuple[List[int], int, int]]) -> None:
        self.samples = samples

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        ids, length, label = self.samples[idx]
        return (
            torch.tensor(ids, dtype=torch.long),
            torch.tensor(length, dtype=torch.long),
            torch.tensor(label, dtype=torch.long),
        )


def encode_tokens(tokens: List[str], vocab: Dict[str, int], max_len: int = MAX_SEQ_LEN) -> Tuple[List[int], int]:
    ids = [vocab.get(tok, vocab[UNK_TOKEN]) for tok in tokens[:max_len]]
    length = max(1, len(ids))
    while len(ids) < max_len:
        ids.append(vocab[PAD_TOKEN])
    return ids, length


def compute_confusion_and_report(
    y_true: List[int], y_pred: List[int], intents: List[str]
) -> Tuple[List[List[int]], Dict[str, Dict[str, float]]]:
    n = len(intents)
    cm = [[0 for _ in range(n)] for _ in range(n)]
    for t, p in zip(y_true, y_pred):
        cm[t][p] += 1

    report: Dict[str, Dict[str, float]] = {}
    for i, name in enumerate(intents):
        tp = cm[i][i]
        fp = sum(cm[r][i] for r in range(n) if r != i)
        fn = sum(cm[i][c] for c in range(n) if c != i)
        support = sum(cm[i])
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
        report[name] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1_score": round(f1, 4),
            "support": support,
        }
    return cm, report


def train_and_evaluate() -> None:
    random.seed(42)
    torch.manual_seed(42)

    dataset_path = Path(__file__).resolve().parent / "dataset.json"
    with open(dataset_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    intents: List[str] = raw_data["intents"]
    intent_to_idx = {intent: i for i, intent in enumerate(intents)}
    examples = raw_data["examples"]

    # Build vocabulary from preprocessed canonical tokens
    vocab: Dict[str, int] = {PAD_TOKEN: 0, UNK_TOKEN: 1}
    grouped_by_label: Dict[int, List[Tuple[List[str], int]]] = defaultdict(list)

    for item in examples:
        tokens, _, _ = preprocess_utterance(item["text"])
        for tok in tokens:
            if tok not in vocab:
                vocab[tok] = len(vocab)
        label = intent_to_idx[item["intent"]]
        grouped_by_label[label].append((tokens, label))

    # Stratified 80/20 train/validation split
    train_raw: List[Tuple[List[str], int]] = []
    val_raw: List[Tuple[List[str], int]] = []
    for label, items in grouped_by_label.items():
        random.shuffle(items)
        split_pt = max(1, int(len(items) * 0.8))
        train_raw.extend(items[:split_pt])
        val_raw.extend(items[split_pt:])

    train_samples = [(*encode_tokens(toks, vocab), lbl) for toks, lbl in train_raw]
    val_samples = [(*encode_tokens(toks, vocab), lbl) for toks, lbl in val_raw]

    train_loader = DataLoader(IntentDataset(train_samples), batch_size=16, shuffle=True)
    val_loader = DataLoader(IntentDataset(val_samples), batch_size=32, shuffle=False)

    model = IntentGRUClassifier(
        vocab_size=len(vocab),
        embed_dim=48,
        hidden_dim=64,
        num_classes=len(intents),
        num_layers=1,
        dropout=0.2,
        pad_idx=vocab[PAD_TOKEN],
    )

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.005, weight_decay=1e-4)

    epochs = 65
    final_train_loss = 0.0
    val_acc = 0.0

    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for input_ids, lengths, labels in train_loader:
            optimizer.zero_grad()
            logits = model(input_ids, lengths)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        final_train_loss = total_loss / max(1, len(train_loader))

        if epoch % 15 == 0 or epoch == epochs:
            model.eval()
            correct = 0
            total = 0
            with torch.no_grad():
                for input_ids, lengths, labels in val_loader:
                    logits = model(input_ids, lengths)
                    preds = logits.argmax(dim=1)
                    correct += (preds == labels).sum().item()
                    total += labels.size(0)
            val_acc = correct / max(1, total)
            print(f"Epoch {epoch:02d}/{epochs} | Train Loss: {final_train_loss:.4f} | Val Acc: {val_acc:.2%}")

    # Evaluate on held-out validation set for Confusion Matrix & Classification Report
    model.eval()
    y_true: List[int] = []
    y_pred: List[int] = []
    with torch.no_grad():
        for input_ids, lengths, labels in val_loader:
            logits = model(input_ids, lengths)
            preds = logits.argmax(dim=1)
            y_true.extend(labels.tolist())
            y_pred.extend(preds.tolist())

    cm, report = compute_confusion_and_report(y_true, y_pred, intents)

    print("\n--- Validation Confusion Matrix ---")
    header = "True\\Pred".ljust(20) + " ".join(i[:6].rjust(7) for i in intents)
    print(header)
    for i, row in enumerate(cm):
        print(intents[i][:18].ljust(20) + " ".join(str(v).rjust(7) for v in row))

    print("\n--- Classification Report (Validation Split) ---")
    for name, metrics in report.items():
        print(
            f"{name:20s} | P: {metrics['precision']:.2f} | R: {metrics['recall']:.2f} | "
            f"F1: {metrics['f1_score']:.2f} | Support: {metrics['support']}"
        )

    # Final fine-tuning pass on full dataset before saving deployment weights
    full_samples = train_samples + val_samples
    full_loader = DataLoader(IntentDataset(full_samples), batch_size=16, shuffle=True)
    for _ in range(15):
        model.train()
        for input_ids, lengths, labels in full_loader:
            optimizer.zero_grad()
            logits = model(input_ids, lengths)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()

    artifacts_dir = BACKEND_DIR / "app" / "models" / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    model_path = artifacts_dir / "intent_gru.pt"
    meta_path = artifacts_dir / "intent_meta.json"
    eval_path = artifacts_dir / "eval_report.json"

    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "vocab_size": len(vocab),
            "embed_dim": 48,
            "hidden_dim": 64,
            "num_classes": len(intents),
            "max_seq_len": MAX_SEQ_LEN,
        },
        model_path,
    )

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "vocab": vocab,
                "intents": intents,
                "max_seq_len": MAX_SEQ_LEN,
                "total_examples": len(examples),
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    # Run example predictions with the saved model
    model.eval()
    sample_queries = [
        "Mera bijli da bill check karo.",
        "Mujhe government scheme ke baare mein batao.",
        "Clinic appointment book karni hai.",
        "Aaj mausam kaisa hai?",
    ]
    sample_outputs: List[Dict[str, Any]] = []
    print("\n--- Example Inference Predictions ---")
    for q in sample_queries:
        toks, norm, lang = preprocess_utterance(q)
        ids, length = encode_tokens(toks, vocab)
        with torch.no_grad():
            logits = model(torch.tensor([ids]), torch.tensor([length]))
            probs = torch.softmax(logits, dim=1).squeeze(0)
            best_idx = int(torch.argmax(probs).item())
            conf = round(float(probs[best_idx].item()), 4)
            pred_intent = intents[best_idx]
        sample_outputs.append(
            {
                "query": q,
                "normalized": norm,
                "predicted_intent": pred_intent,
                "confidence": conf,
            }
        )
        print(f"Query: '{q}' -> {pred_intent} ({conf:.4f}) [norm: '{norm}']")

    with open(eval_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "total_examples": len(examples),
                "train_examples": len(train_samples),
                "val_examples": len(val_samples),
                "vocab_size": len(vocab),
                "final_train_loss": round(final_train_loss, 4),
                "validation_accuracy": round(val_acc, 4),
                "confusion_matrix": cm,
                "classification_report": report,
                "example_predictions": sample_outputs,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    print(f"\nSaved GRU model to {model_path} and evaluation report to {eval_path}")


if __name__ == "__main__":
    train_and_evaluate()
