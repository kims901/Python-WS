import jsonlines
from datasets import load_dataset, Dataset


def tokenize_and_split_dataset(training_config, tokenizer):
    # Example implementation: load dataset, tokenize, and split
    if training_config["dataset"]["use_hf"]:
        dataset = load_dataset(training_config["dataset"]["path"])
        data = dataset["train"]
    else:
        data = []
        with jsonlines.open(training_config["dataset"]["path"]) as reader:
            for obj in reader:
                data.append(obj)
    # Tokenize
    # tokenized_data = [
    #     {
    #         "input": item,
    #         "tokens": tokenizer(
    #             str(item),
    #             truncation=True,
    #             max_length=training_config["model"]["max_length"],
    #         ),
    #     }
    #     for item in data
    # ]

    tokenized_data = [
        tokenizer(
            str(item),
            truncation=True,
            max_length=training_config["model"]["max_length"],
        )
        for item in data
    ]

    # Split into train and test (80/20 split)
    split_idx = int(0.8 * len(tokenized_data))
    train_ds = tokenized_data[:split_idx]
    test_ds = tokenized_data[split_idx:]
    return train_ds, test_ds, data


def convert_to_hf_dataset(tokenized_data):
    features = []
    for ex in tokenized_data:
        input_ids = ex.data["input_ids"]
        attention_mask = ex.data["attention_mask"]

        features.append(
            {
                "input_ids": input_ids,
                "attention_mask": attention_mask,
                "labels": list(
                    input_ids
                ),  # For causal LM, labels are the same as input_ids
            }
        )
    return Dataset.from_list(features)


def inference(text, model, tokenizer, max_input_tokens=1000, max_output_tokens=100):
    # Tokenize
    input_ids = tokenizer(text, return_tensors="pt")

    # Generate
    device = model.device
    generated_token_with_prompt = model.generate(
        **input_ids.to(device), max_length=max_output_tokens
    )

    # Decode
    generated_text_with_prompt = tokenizer.batch_decode(
        generated_token_with_prompt, skip_special_tokens=True
    )

    # Strip the Prompt
    generated_text_answer = generated_text_with_prompt[0][len(text) :]

    return generated_text_answer
