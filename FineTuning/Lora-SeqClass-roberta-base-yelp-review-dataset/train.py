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

# define label maps
label2id = {"1 star": 0, "2 stars": 1, "3 stars": 2, "4 stars": 3, "5 stars": 4}
id2label = {0: "1 star", 1: "2 stars", 2: "3 stars", 3: "4 stars", 4: "5 stars"}

model = AutoModelForSequenceClassification.from_pretrained(
    model_name, num_labels=5, label2id=label2id, id2label=id2label
)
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
    dataset["train"].shuffle(seed=42).select(range(1000))
)  # use a subset for quick training
validation_dataset = dataset["test"].shuffle(seed=42).select(range(1000))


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
    r=32,
    lora_alpha=64,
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
    num_train_epochs=10,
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

# bert_trainer.train()


# moving model to mps device if available
if torch.backends.mps.is_available():
    device = torch.device("mps")
else:
    device = torch.device("cpu")

# model.to(device)

# Save the final model
# model.save_pretrained("./output/final_roberta_model")

print("Training complete. Model saved to ./output/final_roberta_model")


# Create base model with the same configuration as the trained model
base_model = AutoModelForSequenceClassification.from_pretrained(
    model_name, num_labels=5, label2id=label2id, id2label=id2label
)

base_with_adapters = PeftModel.from_pretrained(
    base_model, "./output/final_roberta_model"
)  # folder where the model is saved

print("Base model with adapters:")

merged_model = base_with_adapters.merge_and_unload()
merged_model.save_pretrained("./output/merged_roberta_model")

print("Merged model saved to ./output/merged_roberta_model")


merged_model.to(device)

text_list = [
    """I got 'new' tires from them and within two weeks got a flat. I took my car to a local mechanic to see if 
i could get the hole patched, but they said the reason I had a flat was because the previous patch had blown - WAIT, WHAT? 
I just got the tire and never needed to have it patched? This was supposed to be a new tire. \nI took the tire over to Flynn's and they 
told me that someone punctured my tire, then tried to patch it. So there are resentful tire slashers? I find that very unlikely. 
After arguing with the guy and telling him that his logic was far fetched he said he'd give me a new tire \"this time\". \nI will 
never go back to Flynn's b/c of the way this guy treated me and the simple fact that they gave me a used tire!""",
    """ This is a tiny Starbucks and it locations like this (although cute) makes you wonder if your really meant to hang out or just grab your coffee and leave. Leaving is always a good idea at this location anyway since you have a nice fountain in the back with benches and it is a central part of the Waterfront Shopping. \n\nStarbuck isn't my favorite coffee chain by any means. Is it just me or do all Starbuck coffees taste a little burnt and bitter? No matter how trendy, cool and upscale their establishments are I can't get around the yicky tasting bitterness of Staryucks regular coffees. Talk about over roasting a bean...Maybe something has changed with their regular coffee but I have not drank it in about a year. I am not one for soy caramel latte foofy stuff. Still I'll give the establishment tres estrellas for the fact that their espresso is acceptable and doesn't taste half as bad as the regular coffee bean.
""",
    """So.Much.Fun! \n\nI WISH I could play a song at the drop of a hat. Too bad I never took piano lessons and I'd probably end up mumbling half the lyrics other than the chorus. Unless it's Salt n' Pepa's Shoop. \n\nThis is a really great place to go when you have out of town guests or are looking for a fun place to take someone for a birthday celebration or a fun night out. It's just something different to do other than boozing it up at the bars on a Saturday night. \n\nKeep in mind you'll be paying around a $5-10 cover plus whatever drinks and food you get. The good thing is the food is coming from the attached Rock Bottom Brewery. So a lot of it is restaurant quality good. Plus the brewery beer is actually pretty good! OF course you will be paying restaurant price drinks...so of course they're up charged a bit. But you do pay for the whole experience....so you gotta get into the spirit with some spirits! \n\nThe guys who play are incredibly talented. There's 2 guys that will take requests and play songs on the piano. They pretty much play ANYTHING you ask. Contemporary songs, throw back songs, fight songs, rap songs, pop songs. You name it, they play it. \n\nMy favorite part is when they switch out to another two guys. They'll all four get on stage and play two piano's, a guitar and drums. They usually rock out with some fun familiar songs (um, Journey, of course!). \n\nThe birthday song is seriously the best. They sing to you....and call you some names....with expletives. But in a totally nice way of course. You just have to go!
""",
]

print("Trained model predictions:")
print("-------------------------")
for text in text_list:
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
    inputs = {k: v.to(device) for k, v in inputs.items()}

    logits = model(**inputs).logits
    prediction = torch.argmax(logits)
    print(f"Text: {text} | Prediction: {model.config.id2label[prediction.item()]}")
