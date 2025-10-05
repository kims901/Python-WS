from datasets import load_dataset, DatasetDict, Dataset

from transformers import (
    AutoTokenizer,
    AutoConfig,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments,
    DataCollatorWithPadding,
)
from peft import peft_model, PeftConfig, get_peft_model, LoraConfig
import torch
import evaluate
import numpy as np

model_checkpoint = "distilbert-base-uncased"

# define label maps
label2id = {"negative": 0, "positive": 1}
id2label = {0: "negative", 1: "positive"}

# generate classification model from model checkpoint
model = AutoModelForSequenceClassification.from_pretrained(
    model_checkpoint, num_labels=2, label2id=label2id, id2label=id2label
)

# load dataset
dataset = load_dataset("shawhin/imdb-truncated")


print(dataset)

# load tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_checkpoint, add_prefix_space=True)


# create tokenization function
def tokenize_function(example):
    # extract text from example
    text = example["text"]
    # tokenize and truncate text
    tokenizer.truncation_side = "left"
    tokenized_inputs = tokenizer(
        text, return_tensors="np", truncation=True, max_length=512
    )
    return tokenized_inputs


# add pad toeknn if it is not already there
if tokenizer.pad_token is None:
    tokenizer.add_special_tokens({"pad_token": "[PAD]"})
    model.resize_token_embeddings(len(tokenizer))

# tokenize train and test datasets
tokenized_datasets = dataset.map(tokenize_function, batched=True)
print(tokenized_datasets)

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

# import accuracy metric
accuracy_metric = evaluate.load("accuracy")


# define compute metrics function
def compute_metrics(p):
    predictions, labels = p
    preds = np.argmax(predictions, axis=1)
    return {"accuracy": accuracy_metric.compute(predictions=preds, references=labels)}


# define list of examples
text_list = [
    "It was good.",
    "Not a fan, don't recommed.",
    "Better than the first one.",
    "This is not worth watching even once.",
    "This one is a pass.",
]

print("Untrained model predictions:")
print("-------------------------")

for text in text_list:
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
    # compute logits
    logits = model(**inputs).logits
    # convert logits to labels
    prediction = torch.argmax(logits)

    print(f"Text: {text} | Prediction: {model.config.id2label[prediction.item()]}")


peft_config = LoraConfig(
    task_type="SEQ_CLS", r=4, lora_alpha=32, lora_dropout=0.01, target_modules=["q_lin"]
)

model = get_peft_model(model, peft_config)
print(model.print_trainable_parameters())

print("Model after PEFT:")
print(model)

# hyperparameters
lr = 1e-3
batch_size = 4
num_epochs = 10

# define training args
training_args = TrainingArguments(
    output_dir=model_checkpoint + "-lora-text-classification",
    learning_rate=lr,
    per_device_train_batch_size=batch_size,
    per_device_eval_batch_size=batch_size,
    num_train_epochs=num_epochs,
    weight_decay=0.01,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
)


# create Trainer instance
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_datasets["train"],
    eval_dataset=tokenized_datasets["validation"],
    tokenizer=tokenizer,
    data_collator=data_collator,
    compute_metrics=compute_metrics,
)

# train model
trainer.train()


# moving model to mps device if available
if torch.backends.mps.is_available():
    device = torch.device("mps")
else:
    device = torch.device("cpu")

model.to(device)

model.save_pretrained("final-model/lora-seq-classification")

print("Trained model predictions:")
print("-------------------------")
for text in text_list:
    inputs = tokenizer(
        text, return_tensors="pt", truncation=True, max_length=512
    )
    inputs = {k: v.to(device) for k, v in inputs.items()}

    logits = model(**inputs).logits
    prediction = torch.argmax(logits)
    print(f"Text: {text} | Prediction: {model.config.id2label[prediction.item()]}")
