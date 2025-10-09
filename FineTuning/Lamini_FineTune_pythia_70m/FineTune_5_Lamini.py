import pandas as pd
import lamini

model = "EleutherAI/pythia-410m"

# Replace BasicModelRunner with the current Lamini API
lm = lamini.Lamini(
    model_name=model, api_key="<YOUR-LAMINI-API-KEY>", api_url="https://app.lamini.ai"
)


lm.api_key = "YOUR-LAMINI-API-KEY"
lm.api_url = "https://app.lamini.ai"

dataset_name = "lamini_docs.jsonl"
dataset_path = f"Lamini_FineTune/{dataset_name}"

# Upload the local jsonlines file to Lamini (this returns a dataset id)
ds_id = None
try:
    lm.upload_file(dataset_path, input_key="question", output_key="answer")
    # upload_file in some lamini versions returns None; fallback to telling the user
    ds_id = dataset_path
except Exception:
    # If upload_file isn't available or fails, try reading locally and uploading via upload_data
    import json

    data = []
    with open(dataset_path, "r", encoding="utf-8") as fh:
        for line in fh:
            try:
                obj = json.loads(line)
                data.append(
                    {
                        "input": obj.get("question")
                        or obj.get("input")
                        or obj.get("q"),
                        "output": obj.get("answer")
                        or obj.get("output")
                        or obj.get("a"),
                    }
                )
            except Exception:
                continue
    ds_id = lm.upload_data(data)

# Train the model on the uploaded dataset (train_and_wait will block until finished)
job_id = lm.train_and_wait(
    ds_id, finetune_args={"steps": 5}, custom_model_name="lamini_docs_small"
)

# Evaluate the job (evaluate expects a job id)
out = lm.evaluate(job_id)

lofd = []
for e in out["eval_results"]:
    q = f"{e['input']}"
    at = f"{e['outputs'][0]['output']}"
    ab = f"{e['outputs'][1]['output']}"
    di = {"question": q, "trained model": at, "Base Model": ab}
    lofd.append(di)
df = pd.DataFrame.from_dict(lofd)
style_df = df.style.set_properties(**{"text-align": "left"})
style_df = style_df.set_properties(**{"vertical-align": "text-top"})
style_df
