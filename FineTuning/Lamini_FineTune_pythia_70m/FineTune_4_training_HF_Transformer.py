import datasets
import tempfile
import logging
import random
import configparser
import yaml
import time
import torch
import transformers
import pandas as pd
import jsonlines
import lamini

from utilities import tokenize_and_split_dataset, inference, convert_to_hf_dataset
from transformers import AutoTokenizer, AutoModelForCausalLM
from transformers import TrainingArguments, Trainer
# from llama import BasicModelRunner

# Load configuration from project `config.ini` (replace missing local `config` module)
config = configparser.ConfigParser()
read_files = config.read("config.ini")

dataset_name = "lamini_docs.jsonl"
dataset_path = f"Lamini_FineTune/{dataset_name}"
use_hf = False

dataset_path = "lamini/lamini_docs"
use_hf = True

model_name = "EleutherAI/pythia-70m"

training_config = {
    "model": {"pretrained_name": model_name, "max_length": 9000},
    "dataset": {"path": dataset_path, "use_hf": use_hf},
    "verbose": True,
}

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

### tokenize and split to get the training and test datasets
train_ds, test_ds, data = tokenize_and_split_dataset(training_config, tokenizer)

train_ds = convert_to_hf_dataset(train_ds)
test_ds = convert_to_hf_dataset(test_ds)


print(f"Train dataset size: {len(train_ds)}")
print(f"Test dataset size: {len(test_ds)}")

base_model = AutoModelForCausalLM.from_pretrained(model_name)

# for apple GPUs use mps
device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")

# cuda is for NVDIA GPUs only
# device_count = torch.cuda.device_count()
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

base_model.to(device)

### Try the base model before training
test_text = data[0]["question"]
print("Question input (test):", test_text)
print(f"Correct answer from Lamini docs: {data[0]['answer']}")
print("Model answer before Fine tuning:")
print(inference(test_text, base_model, tokenizer))


### Setup Training
max_steps = 10

trained_model_name = f"lamini_docs_{max_steps}_steps_model"
output_dir = trained_model_name


training_args = TrainingArguments(
    learning_rate=2e-5,
    num_train_epochs=1,
    max_steps=max_steps,
    per_device_train_batch_size=1,
    output_dir=output_dir,
    overwrite_output_dir=True,
    disable_tqdm=False,
    eval_steps=120,
    save_steps=120,
    warmup_steps=1,
    per_device_eval_batch_size=1,
    eval_strategy="steps",
    logging_strategy="steps",
    logging_steps=1,
    optim="adafactor",
    gradient_accumulation_steps=4,
    gradient_checkpointing=False,
    load_best_model_at_end=True,
    save_total_limit=1,
    metric_for_best_model="eval_loss",
    greater_is_better=False,
)


model_flops = (
    base_model.floating_point_ops(
        {"input_ids": torch.zeros((1, training_config["model"]["max_length"]))}
    )
    * training_args.gradient_accumulation_steps
)

print(base_model)
print("Memory footprint", base_model.get_memory_footprint() / 1e9, "GB")
print("FLOPs per forward pass:", model_flops / 1e9, "GFLOPs")

trainer = Trainer(
    model=base_model,
    args=training_args,
    train_dataset=train_ds,
    eval_dataset=test_ds,
)

trainer.model_flops = model_flops
trainer.total_steps = max_steps


### Train a few steps

training_output = trainer.train()


### Save model locally

save_dir = f"{output_dir}/final"
trainer.save_model(save_dir)
print(f"Model saved to {save_dir}")
fine_tuned_slightly_model = AutoModelForCausalLM.from_pretrained(
    save_dir, local_files_only=True
)

fine_tuned_slightly_model.to(device)

### Run slightly trained model
test_question = data[0]["question"]
print("Question input (test):", test_question)

test_answer = data[0]["answer"]
print(f"Correct answer: {test_answer}")

print("Finetuned slightly model answer:")
print(inference(test_question, fine_tuned_slightly_model, tokenizer))


### Run same model trained for two epochs '
finetuned_longer_model = AutoModelForCausalLM.from_pretrained("lamini/lamini_docs_finetuned")
tokenizer = AutoTokenizer.from_pretrained("lamini/lamini_docs_finetuned")

finetuned_longer_model.to(device)
print("Finetuned longer model answer:")
print(inference(test_question, finetuned_longer_model, tokenizer))