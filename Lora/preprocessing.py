import json

instructions = []

with open("Lora/data/dataset_1.json", "r") as f:
    dataset = json.load(f)
    for key, value in dataset.items():
        for pairs in value["generated"]:
            instructions.append(
                pairs
            )

with open("Lora/data/dataset_2.json", "w") as f:
    json.dump(instructions, f, indent=4)