import jsonlines
import itertools
import pandas as pd
from pprint import pprint

import datasets
from datasets import load_dataset

filename = "/Users/home/Library/Mobile Documents/com~apple~CloudDocs/Data/AI Python/Python-WS/FineTune/lamini_docs.jsonl"
instruction_ds_df = pd.read_json(filename, lines=True)

# print(f"Read {len(instruction_ds_df)} records from {filename}")
examples = instruction_ds_df.to_dict()

# text = examples["question"][0] + examples["answer"][0]

# print(text)

prompt_template_qa = """### Question:
{question}

### Answer:
{answer}
"""

prompt_template_q = """### Question:
{question}

### Answer:
"""

num_examples = len(examples["question"])
finetuning_ds_text_only = []
finetuning_ds_question_answer = []

for i in range(num_examples):
    question = examples["question"][i]
    answer = examples["answer"][i]

    text_with_prompt_template_qa = prompt_template_qa.format(
        question=question, answer=answer
    )
    finetuning_ds_text_only.append({"text": text_with_prompt_template_qa})


    text_with_prompt_template_q = prompt_template_q.format(
        question=question
    )
    finetuning_ds_question_answer.append({"question": text_with_prompt_template_q, "answer": answer})

# pprint(finetuning_ds_text_only[0])

# pprint(finetuning_ds_question_answer[0])

with jsonlines.open(f"lamini_docs_processed.jsonl", mode="w") as writer:
    writer.write_all(finetuning_ds_question_answer)