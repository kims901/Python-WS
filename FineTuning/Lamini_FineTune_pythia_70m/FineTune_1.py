import jsonlines
import itertools
import pandas as pd
from pprint import pprint

import datasets
from datasets import load_dataset

# The Hugging Face dataset id is case-sensitive. "ANSI" style or mixed-case
# ids may cause `DataFilesNotFoundError`. Try the common canonical ids in
# order and provide actionable errors if none are available.
dataset_candidates = [
    "common-pile/caselaw_access_project",  # canonical, lowercase
    "",        # alternate community name
]
pretrained_ds = None
last_exc = None
for ds_name in dataset_candidates:
    try:
        pretrained_ds = load_dataset(ds_name, split="train", streaming=True)
        print(f"Loaded dataset: {ds_name}")
        break
    except datasets.exceptions.DataFilesNotFoundError as e:
        print(f"No data files found for '{ds_name}': {e}")
        last_exc = e
    except Exception as e:
        # capture network/permission errors or other failures and keep trying
        print(f"Error loading '{ds_name}': {e}")
        last_exc = e

if pretrained_ds is None:
    raise RuntimeError(
        "No supported data files found for any candidate dataset IDs. "
        "Try: 1) check your internet connection, 2) ensure the 'datasets' library can access the Hugging Face hub, "
        "or 3) use a local dataset path instead of a hub id. Last error: "
        + (str(last_exc) if last_exc is not None else "unknown")
    )

n = 5
print("Pretrained dataset:")
top_n = itertools.islice(pretrained_ds, n)
for i in top_n:
    print(i)
