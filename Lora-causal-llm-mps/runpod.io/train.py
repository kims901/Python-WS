from datasets import load_dataset
from colorama import Fore

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model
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

# Set up device and device mapping for MPS
if torch.backends.mps.is_available():
    device = torch.device("mps")
    device_map = "mps"
    compute_dtype = torch.float16
    print("Using MPS (Metal Performance Shaders) for training")
elif torch.cuda.is_available():
    device_map = {"": torch.cuda.current_device()}
    # choose compute dtype based on device BF16 support
    if hasattr(torch.cuda, "is_bf16_supported") and torch.cuda.is_bf16_supported():
        compute_dtype = torch.bfloat16
    else:
        compute_dtype = torch.float16
    device = torch.device("cuda")
    print("Using CUDA for training")
else:
    device = torch.device("cpu")
    device_map = "cpu"
    compute_dtype = torch.float32
    print("Using CPU for training")


train_dataset = dataset.map(
    lambda batch: format_chat_template(batch, tokenizer),
    num_proc=1,
    batched=True,
    batch_size=8,
)

print(Fore.MAGENTA + str(train_dataset[0]) + Fore.RESET)

# No quantization config needed for MPS



model = AutoModelForCausalLM.from_pretrained(
    basemodel,
    device_map=device_map,
    token=llama_key,
    cache_dir="output/workspace",
    trust_remote_code=True,
    torch_dtype=compute_dtype,
)




print(Fore.YELLOW + str(model) + Fore.RESET)
print(Fore.CYAN + f"Model parameters count: {sum(p.numel() for p in model.parameters())}" + Fore.RESET)

model.gradient_checkpointing_enable()
# No quantization preparation needed for MPS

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

# Configure training arguments for MPS compatibility
training_args = SFTConfig(
    output_dir="output/meta-llama/Llama-3.2-1B", 
    num_train_epochs=20, 
    bf16=False,  # bfloat16 not supported on MPS
    fp16=False, #torch.backends.mps.is_available(),  # Use fp16 on MPS for better performance
    per_device_train_batch_size=1,
    gradient_accumulation_steps=4,
    logging_steps=10,
    save_steps=1000,
    dataloader_drop_last=True,
    # MPS-specific optimizations
    dataloader_num_workers=0 if torch.backends.mps.is_available() else 2,
    remove_unused_columns=False,
)

trainer = SFTTrainer(
    model=model,
    train_dataset=train_dataset,
    args=training_args,
    peft_config=peft_config,
)

# trainer.to(device)

trainer.train()

trainer.save_model("output/complete_checkpoint")


trainer.model.save_pretrained("output/final_model")
