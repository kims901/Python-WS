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

from utilities import tokenize_and_split_dataset, inference
from transformers import AutoTokenizer, AutoModelForCausalLM
from transformers import TrainingArguments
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
    "model": {"pretrained_name": model_name, "max_length": 2048},
    "dataset": {"path": dataset_path, "use_hf": use_hf},
    "verbose": True,
}

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

train_ds, test_ds = tokenize_and_split_dataset(training_config, tokenizer)
print(f"Train dataset size: {len(train_ds)}")
print(f"Test dataset size: {len(test_ds)}")

base_model = AutoModelForCausalLM.from_pretrained(model_name)

# for apple GPUs use mps
device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")

# cuda is for NVDIA GPUs only
# device_count = torch.cuda.device_count()
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

base_model.to(device)

test_text = test_ds[0]["input"]["question"]
print("Question input (test):", test_text)
print(f"Correct answer from Lamini docs: {test_ds[0]["input"]['answer']}")
print("Model answer before Fine tuning:")
print(inference(test_text, base_model, tokenizer))
