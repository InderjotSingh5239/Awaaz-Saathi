"""
PyTorch GRU Sequence Model for Multilingual Intent Classification.
Demonstrates real recurrent sequence processing:
Embedding -> Bidirectional GRU -> Attention/Final Hidden -> Linear -> Softmax.
"""

import torch
import torch.nn as nn


class IntentGRUClassifier(nn.Module):
    """Lightweight CPU-friendly GRU-based intent classifier."""

    def __init__(
        self,
        vocab_size: int,
        embed_dim: int = 48,
        hidden_dim: int = 64,
        num_classes: int = 7,
        num_layers: int = 1,
        dropout: float = 0.2,
        pad_idx: int = 0,
    ) -> None:
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=pad_idx)
        self.gru = nn.GRU(
            input_size=embed_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.dropout = nn.Dropout(dropout)
        # Bidirectional GRU produces hidden_dim * 2
        self.fc = nn.Linear(hidden_dim * 2, num_classes)

    def forward(self, input_ids: torch.Tensor, lengths: torch.Tensor) -> torch.Tensor:
        """
        Args:
            input_ids: Tensor of shape (batch_size, seq_len)
            lengths: Actual non-padded lengths of shape (batch_size,)
        Returns:
            logits: Tensor of shape (batch_size, num_classes)
        """
        embedded = self.dropout(self.embedding(input_ids))
        # Pack padded sequences so GRU ignores padding tokens
        clamped_lengths = lengths.clamp(min=1).cpu()
        packed = nn.utils.rnn.pack_padded_sequence(
            embedded, clamped_lengths, batch_first=True, enforce_sorted=False
        )
        _, hidden = self.gru(packed)
        # hidden shape: (num_layers * 2, batch_size, hidden_dim)
        # Concatenate final forward and backward hidden states
        forward_last = hidden[-2, :, :]
        backward_last = hidden[-1, :, :]
        combined = torch.cat([forward_last, backward_last], dim=1)
        out = self.fc(self.dropout(combined))
        return out
