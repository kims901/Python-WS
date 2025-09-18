from datasets import load_dataset
from colorama import Fore

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import prepare_model_for_kbit_training, LoraConfig, get_peft_model
from trl import SFTConfig, SFTTrainer  # Add this import

dataset = load_dataset("Lora/data_final", split="train")


def format_chat_template(batch, tokenizer):
    system_prompt = """You are a helpful, honest and harmless assitant designed to help 
    engineers. Think through each question logically and provide an answer. Don't make things up, 
    if you're unable to answer a question advise the user that you're unable to answer 
    as it is outside of your scope."""

    tokenizer.chat_template = "{% set loop_messages = messages %}{% for message in loop_messages %}{% set content = '<|start_header_id|>' + message['role'] + '<|end_header_id|>\n\n'+ message['content'] | trim + '<|eot_id|>' %}{% if loop.index0 == 0 %}{% set content = bos_token + content %}{% endif %}{{ content }}{% endfor %}{% if add_generation_prompt %}{{ '<|start_header_id|>assistant<|end_header_id|>\n\n' }}{% endif %}"

    samples = []
    questions = batch["question"]
    answers = batch["answer"]
    for i in range(len(questions)):
        question = questions[i]
        answer = answers[i]
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ]
        sample = tokenizer.apply_chat_template(messages, tokenize=False)
        samples.append(sample)

        return {
            "instructions": questions,
            "responses": answers,
            "text": samples,
        }


basemodel = "meta-llama/Llama-3.2-1B"

tokenizer = AutoTokenizer.from_pretrained(
    basemodel, trust_remote_code=True, token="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"
)

train_dataset = dataset.map(
    lambda batch: format_chat_template(batch, tokenizer),
    num_proc=2,
    batched=True,
    batch_size=1,
)

# print(Fore.YELLOW + str(train_dataset[0]) + Fore.RESET)

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_type=torch.float16,
)

device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")


model = AutoModelForCausalLM.from_pretrained(
    basemodel,
    device_map="auto",
    quantization_config=quantization_config,
    token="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",
    cache_dir="Lora/workspace",
)

print(Fore.YELLOW + str(model) + Fore.RESET)
print(Fore.CYAN + str(model.parameters()) + Fore.RESET)

model.gradients_checkpointing_enable()
model = prepare_model_for_kbit_training(model)

peft_config = LoraConfig(
    r=8,
    lora_alpha=32,
    target_modules="all_linear",
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
)

model = get_peft_model(model, peft_config)


trainer = SFTTrainer(
    model=model,
    train_dataset=train_dataset,
    args=SFTConfig(output_dir="meta-llama/Llama-3.2-1B", num_train_epochs=3),
    peft_config=peft_config,
)


trainer.save_model("completed_checkpoint")
trainer.model.save_pretrained("final_model")
