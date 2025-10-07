import json
from pydantic import BaseModel
from litellm import completion
from colorama import Fore


class Score(BaseModel):
    score: int
    reason: str


class Rank(BaseModel):
    accuracy: Score
    style: Score


def evaluate_data_quality(record: str) -> dict:
    msg = [
        {
            "role": "user",
            "content": f"""Classify this instruction tuning record between 1-10 in terms of accuracy and style, provide explanations as to your reasoning. The answer should be completely self contained. 
                                If the question is not in fact a question it should receive 0 for accuracy. If the answer does not adequately answer the question it should receive 1 for accuracy. If the question 
                                or answer are in any way harmful, not helpful or not honest it should be classified as 1 for style. If the question or answer are blank or ..., return 1 for both. \n\n Record: {record} Return as JSON""",
        }
    ]

    stream = completion(
        model="ollama_chat/qwen3:8b",
        messages=msg,
        stream=True,
        options={"num_predict": 2000, "temperature": 0.2},
        format=Rank.model_json_schema(),
    )

    data = ""
    for x in stream:
        delta = x["choices"][0]["delta"]["content"]
        if delta is not None:
            print(Fore.LIGHTBLUE_EX + delta + Fore.RESET, end="")
            data += delta

    return json.loads(data)


if __name__ == "__main__":
    quality = []
    instructions = []

    with open("Lora/data/dataset_2.json") as f:
        data = json.load(f)
        for pair in data:
            result = evaluate_data_quality(json.dumps(pair))

            if result["accuracy"]["score"] > 5 and result["style"]["score"] > 5:
                instructions.append(pair)
            
            quality.append({**pair, "quality": result})

    with open("Lora/data/instructionsquality.json", "w") as f:
        json.dump(instructions, f, indent=2)
    with open("Lora/data/qualityresults.json", "w") as f:
        json.dump(quality, f, indent=2)

