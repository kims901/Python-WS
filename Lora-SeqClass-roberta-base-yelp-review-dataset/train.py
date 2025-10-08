from datasets import load_dataset
from peft import LoraConfig, PeftModel, TaskType, get_peft_model
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments,
)
import evaluate
import numpy as np
import torch

# Step 1: Load pretrained model and tokenizer
# load model and tokenizer
model_name = "FacebookAI/roberta-base"

model = AutoModelForSequenceClassification.from_pretrained(model_name)
tokenizer = AutoTokenizer.from_pretrained(model_name)

print("----------------------------")
print("model details:")
print(model)
print("----------------------------")


# Step 2: Load and preprocess dataset
# Load dataset
dataset = load_dataset("yelp_review_full")

print("----------------------------")
print("dataset details:")
print(dataset)
print("----------------------------")


training_dataset = (
    dataset["train"].shuffle(seed=42).select(range(50))
)  # use a subset for quick training
validation_dataset = dataset["test"].shuffle(seed=42).select(range(50))


# step 3: Tokenize dataset
# Tokenize dataset
def tokenize_function(examples):
    # Use return_tensors="np" and convert later to avoid tensor conflicts
    return tokenizer(
        examples["text"], padding="max_length", truncation=True, max_length=512
    )


# step 4: Apply LoRA to the model
# Use single-threaded processing to avoid mutex locks
tokenized_training_dataset = training_dataset.map(tokenize_function, batched=True)
tokenized_validation_dataset = validation_dataset.map(
    tokenize_function,
    batched=True,
)
print("----------------------------")
print("tokenized training dataset details:")
print(tokenized_training_dataset)
print("----------------------------")
print("tokenized validation dataset details:")
print(tokenized_validation_dataset)
print("----------------------------")

# step 5: Define training arguments and trainer
# Define LoRA configuration
# You can adjust the parameters as needed
# For more details, refer to the PEFT documentation
# https://huggingface.co/docs/peft/index
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["query", "value"],
    lora_dropout=0.1,
    bias="none",
    task_type=TaskType.SEQ_CLS,
    inference_mode=False,  # Set to False for training
)

# step 6: Apply LoRA to the model (this modifies the model in place)
model = get_peft_model(model, lora_config)

print("----------------------------")
print("model with PEFT details:")
print(model.print_trainable_parameters())
print("----------------------------")

acc = evaluate.load("accuracy")


def compute_accuracy(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    return acc.compute(predictions=preds, references=labels)


# Set training arguments
training_args = TrainingArguments(
    output_dir="./output/checkpoints/",
    eval_strategy="epoch",  # Updated from evaluation_strategy to eval_strategy
    learning_rate=2e-5,
    per_device_train_batch_size=8,  # Reduced batch size for small dataset
    per_device_eval_batch_size=8,
    num_train_epochs=1,
    weight_decay=0.01,
    save_total_limit=1,
    dataloader_num_workers=0,  # Set to 0 to avoid mutex lock issues
    logging_steps=5,  # Add logging for small dataset
)

bert_trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_training_dataset,
    eval_dataset=tokenized_validation_dataset,
    tokenizer=tokenizer,
    compute_metrics=compute_accuracy,
)

bert_trainer.train()


# moving model to mps device if available
if torch.backends.mps.is_available():
    device = torch.device("mps")
else:
    device = torch.device("cpu")

model.to(device)

# Save the final model
model.save_pretrained("./output/final_roberta_model")

print("Training complete. Model saved to ./output/final_roberta_model")


base_model = AutoModelForSequenceClassification.from_pretrained(model_name)

base_with_adapters = PeftModel.from_pretrained(
    base_model, "./output/final_roberta_model"
)  # folder where the model is saved

print("Base model with adapters:")

merged_model = base_with_adapters.merge_and_unload()
merged_model.save_pretrained("./output/merged_roberta_model")

print("Merged model saved to ./output/merged_roberta_model")
