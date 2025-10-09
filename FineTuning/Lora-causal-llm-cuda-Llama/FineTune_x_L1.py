from docling.document_converter import DocumentConverter
from docling.chunking import HybridChunker
from colorama import Fore

import json
from typing import List
from pydantic import BaseModel
from litellm import completion
from generated_prompt import prompt_template
from llm_call import llm_call

if __name__ == "__main__":
    converter = DocumentConverter()
    doc = converter.convert("Lamini_FineTune/tm1.pdf").document

    # error: docling.document_converter import DocumentConverter throws urllib.error.URLError:
    # <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed:
    # unable to get local issuer certificate (_ssl.c:1028)>

    # SOLUTION: ensure certifi is installed in your venv:
    # CERT_PATH=$(python -m certifi)
    # export SSL_CERT_FILE=${CERT_PATH}
    # export REQUESTS_CA_BUNDLE=${CERT_PATH}

    chunker = HybridChunker()
    chunks = chunker.chunk(dl_doc=doc)

    dataset = {}
    for i, chunk in enumerate(chunks):
        print(f"Chunk {i} length: {len(chunk.text)}")
        print(Fore.YELLOW + f"Raw Text: \n{chunk.text[:300]}..." + Fore.RESET)

        enriched_text = chunker.contextualize(chunk=chunk)
        print(f"Enriched Chunk {i} length: {len(enriched_text)}")
        print(
            Fore.LIGHTMAGENTA_EX
            + f"Enriched Text: \n{enriched_text[:300]}..."
            + Fore.RESET
        )
        print("\n\n")

        data = llm_call(enriched_text, num_records=3)

        dataset[i] = {"generated": data["generated"], "content": enriched_text}

    with open("Lora/data/dataset_1.json", "w") as f:
        json.dump(dataset, f, indent=4)
