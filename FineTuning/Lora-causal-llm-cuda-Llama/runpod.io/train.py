from datasets import load_dataset
from colorama import Fore

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import prepare_model_for_kbit_training, LoraConfig, get_peft_model
from trl import SFTConfig, SFTTrainer  # Add this import
from huggingface_hub import login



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
        # "instructions": questions,
        # "responses": answers,
        "text": samples,
    }



llama_key = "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"
basemodel = "meta-llama/Llama-3.2-1B"

dataset = load_dataset("data", split="train")


tokenizer = AutoTokenizer.from_pretrained(
    basemodel, trust_remote_code=True, token=llama_key
)

# Add padding token if it doesn't exist
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

if torch.cuda.is_available():
    # device_map expects the device ordinal for bitsandbytes quantized models
    device_map = {"": torch.cuda.current_device()}
    # choose compute dtype based on device BF16 support
    if hasattr(torch.cuda, "is_bf16_supported") and torch.cuda.is_bf16_supported():
        compute_dtype = torch.bfloat16
    else:
        compute_dtype = torch.float16
elif hasattr(torch, "xpu") and torch.xpu.is_available():
    device_map = {"": torch.xpu.current_device()}
    # assume XPU prefers bfloat16
    compute_dtype = torch.bfloat16
else:
    # Quantized training on CPU is usually not supported, but keep a safe fallback
    device_map = {"": "cpu"}
    compute_dtype = torch.float32

train_dataset = dataset.map(
    lambda batch: format_chat_template(batch, tokenizer),
    num_proc=1,
    batched=True,
    batch_size=8,
)

print(Fore.MAGENTA + str(train_dataset[0]) + Fore.RESET)

compute_dtype = torch.float

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    # use the compute dtype we selected based on device capability
    bnb_4bit_compute_type=compute_dtype,
)



model = AutoModelForCausalLM.from_pretrained(
    basemodel,
    device_map=device_map,
    quantization_config=quantization_config,
    token=llama_key,
    cache_dir="output/workspace",
    trust_remote_code=True,
    torch_dtype=compute_dtype,
)




print(Fore.YELLOW + str(model) + Fore.RESET)
print(Fore.CYAN + str(model.parameters()) + Fore.RESET)

model.gradient_checkpointing_enable()
model = prepare_model_for_kbit_training(model)

peft_config = LoraConfig(
    r=256,
    lora_alpha=512,
    # target_modules="all_linear",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
    
)

model = get_peft_model(model, peft_config)




login(token=llama_key)

trainer = SFTTrainer(
    model=model,
    train_dataset=train_dataset,
    args=SFTConfig(
        output_dir="output/meta-llama/Llama-3.2-1B", 
        num_train_epochs=20, 
        bf16=False,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        logging_steps=10,
        save_steps=1000,
        dataloader_drop_last=True,
    ),
    peft_config=peft_config,
)

# trainer.to(device)

trainer.train()

trainer.save_model("output/complete_checkpoint")


trainer.model.save_pretrained("output/final_model")
