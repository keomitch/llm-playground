# train_conductor.py
"""
Fine‑tune boltuix/bert-lite as the Conductor for the Forum of Bots.
"""

import pandas as pd
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments,
    EarlyStoppingCallback
)
from sklearn.model_selection import train_test_split
import torch
import os
import json
import argparse

# Model name
MODEL_NAME = "boltuix/bert-lite"

def main():
    parser = argparse.ArgumentParser(description="Train the Conductor")
    parser.add_argument("--file", default="synthetic_data_43.csv", help="Training data CSV")
    parser.add_argument("--model", default=MODEL_NAME, help="Base model name")
    parser.add_argument("--output", default="./conductor_model", help="Output directory")
    parser.add_argument("--epochs", type=int, default=3, help="Number of epochs")
    args = parser.parse_args()

    print(f"📊 Loading data from {args.file}...")
    df = pd.read_csv(args.file)
    print(f"   Found {len(df)} examples.")

    # Map role codes to integers
    unique_codes = df["code"].unique()
    code_to_id = {code: i for i, code in enumerate(unique_codes)}
    id_to_code = {i: code for code, i in code_to_id.items()}
    df["label"] = df["code"].map(code_to_id)
    print(f"   {len(unique_codes)} unique roles: {', '.join(unique_codes[:10])}...")

    # Split
    train_texts, val_texts, train_labels, val_labels = train_test_split(
        df["context"].tolist(),
        df["label"].tolist(),
        test_size=0.1,
        random_state=42
    )
    print(f"   Training: {len(train_texts)} examples")
    print(f"   Validation: {len(val_texts)} examples")

    # Load tokenizer and model
    print(f"🔄 Loading {args.model}...")
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model,
        num_labels=len(unique_codes),
        ignore_mismatched_sizes=True
    )

    # Tokenize
    def tokenize(texts):
        return tokenizer(
            texts,
            truncation=True,
            padding=True,
            max_length=512,
            return_tensors="pt"
        )

    train_enc = tokenize(train_texts)
    val_enc = tokenize(val_texts)

    class ConductorDataset(torch.utils.data.Dataset):
        def __init__(self, encodings, labels):
            self.encodings = encodings
            self.labels = labels
        def __getitem__(self, idx):
            item = {key: val[idx] for key, val in self.encodings.items()}
            item["labels"] = torch.tensor(self.labels[idx])
            return item
        def __len__(self):
            return len(self.labels)

    train_dataset = ConductorDataset(train_enc, train_labels)
    val_dataset = ConductorDataset(val_enc, val_labels)

    # Training
    print("🏋️ Starting training...")
    training_args = TrainingArguments(
        output_dir=args.output,
        eval_strategy="steps",
        eval_steps=100,
        save_steps=200,
        learning_rate=3e-5,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        num_train_epochs=args.epochs,
        weight_decay=0.01,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        push_to_hub=False,
        report_to="none"
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
    )

    trainer.train()

    # Save
    print(f"💾 Saving model to {args.output}...")
    trainer.save_model(args.output)
    tokenizer.save_pretrained(args.output)

    # Save mappings
    with open(os.path.join(args.output, "code_to_id.json"), "w") as f:
        json.dump(code_to_id, f)
    with open(os.path.join(args.output, "id_to_code.json"), "w") as f:
        json.dump(id_to_code, f)

    print("✅ Training complete!")
    print(f"   Model saved to: {args.output}")
    print(f"   {len(unique_codes)} roles mapped")

if __name__ == "__main__":
    main()
