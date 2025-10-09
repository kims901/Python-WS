import torch
from transformers import (
    BertForSequenceClassification,
    BertTokenizer,
    AdamW,
    Trainer,
    TrainingArguments,
)

import pandas as pd
from datasets import load_dataset


model_name = "google-bert/bert-base-uncased"

model = BertForSequenceClassification.from_pretrained(model_name, num_labels=3)
tokenizer = BertTokenizer.from_pretrained(model_name)


def sentiment_analysis(text, pmodel, ptokenizer):
    inputs = ptokenizer(
        text, return_tensors="pt", truncation=True, padding=True, max_length=512
    )
    pred = pmodel(**inputs)
    pred_class = torch.argmax(pred.logits, dim=1)
    class_labels = {0: "negative", 1: "neutral", 2: "positive"}
    sentiment = class_labels[pred_class.item()]
    return sentiment


batch_tweets = ["I love programming!", "I hate bugs.", "Debugging is okay."]

tweets = []
for tweet in batch_tweets:
    sentiment = sentiment_analysis(tweet, model, tokenizer)
    tweets.append((tweet, sentiment))

print(tweets)

dataset = load_dataset("mteb/tweet_sentiment_extraction")

print(dataset["train"][0])


df = pd.DataFrame(dataset["train"])
print(df.head(10))


def tokenize_function(examples):
    return tokenizer(
        examples["text"], padding="max_length", truncation=True, max_length=512
    )


tokenized_datasets = dataset.map(tokenize_function, batched=True)

train_dataset = tokenized_datasets["train"].shuffle(seed=124).select(range(500))
eval_dataset = tokenized_datasets["test"].shuffle(seed=124).select(range(100))

df = pd.DataFrame(train_dataset)
print(df.head(10))

training_args = TrainingArguments(
    output_dir=".output/logging",
    num_train_epochs=3,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    evaluation_strategy="epoch",
    learning_rate=2e-5,
    weight_decay=0.01,
    logging_dir=".output/logs",
    logging_steps=1000,
    save_strategy="epoch",
    load_best_model_at_end=True,
    adam_beta1=0.9,
    adam_beta2=0.999,
    no_cuda=True,
)


trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    tokenizer=tokenizer,
)

trainer.train()

trainer.save_model(".output/final_model")
tokenizer.save_pretrained(".output/final_model")


finetuned_model = BertForSequenceClassification.from_pretrained(".output/final_model")
finetuned_tokenizer = BertTokenizer.from_pretrained(".output/final_model")

tweets = []
for tweet in batch_tweets:
    sentiment = sentiment_analysis(tweet, finetuned_model, finetuned_tokenizer)
    tweets.append((tweet, sentiment))

print(tweets)
