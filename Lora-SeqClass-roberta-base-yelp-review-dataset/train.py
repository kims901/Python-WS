from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
)

# load model and tokenizer
model_name = "distilbert-base-uncased"

model = AutoModelForSequenceClassification.from_pretrained(model_name)
tokenizer = AutoTokenizer.from_pretrained(model_name)

print("----------------------------")
print("model details:")
print(model)
print("----------------------------")


# Load dataset
dataset = load_dataset("yelp_review_full")

print("----------------------------")
print("dataset details:")
print(dataset)
print("----------------------------")


training_dataset = (
    dataset["train"].shuffle(seed=42).select(range(1000))
)  # use a subset for quick training
validation_dataset = dataset["test"].shuffle(seed=42).select(range(1000))


def tokenize_function(examples):
    # Use return_tensors="np" and convert later to avoid tensor conflicts
    return tokenizer(
        examples["text"], padding="max_length", truncation=True, max_length=512
    )


# Use single-threaded processing to avoid mutex locks
tokenized_training_dataset = training_dataset.map(
    tokenize_function,
    batched=True,
    num_proc=1,  # Single process to avoid threading issues
    remove_columns=["text"],  # Remove text column to save memory
)
tokenized_validation_dataset = validation_dataset.map(
    tokenize_function,
    batched=True,
    num_proc=1,  # Single process to avoid threading issues
    remove_columns=["text"],  # Remove text column to save memory
)
print("----------------------------")
print("tokenized training dataset details:")
print(tokenized_training_dataset)
print("----------------------------")
print("tokenized validation dataset details:")
print(tokenized_validation_dataset)
print("----------------------------")
