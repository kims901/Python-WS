import bean
from bean import Response
from litellm import completion
from generated_prompt import prompt_template
from colorama import Fore, init
import json

init(autoreset=True)


def llm_call(data: str, num_records: int = 5) -> dict:
    stream = completion(
        model="ollama_chat/qwen3:8b",
        messages=[{"role": "user", "content": prompt_template(data, num_records)}],
        stream=True,
        options={"num_predict": 2000},
        format=Response.model_json_schema(),
    )
    data = ""
    for x in stream:
        delta = x["choices"][0]["delta"]["content"]
        if delta is not None:
            print(Fore.LIGHTBLUE_EX + delta + Fore.RESET, end="")
            data += delta

    return json.loads(data)
