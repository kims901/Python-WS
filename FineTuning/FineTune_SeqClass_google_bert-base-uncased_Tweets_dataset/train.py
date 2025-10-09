import torch
from transformers import BertForSequenceClassification, BertTokenizer, AdamW
import pandas as pd
from datasets import load_dataset


model_name = 'google-bert/bert-base-uncased'

model = BertForSequenceClassification.from_pretrained(model_name, num_labels=3)
tokenizer = BertTokenizer.from_pretrained(model_name)


def sentiment_analysis(text):
    inputs = tokenizer(text, return_tensors='pt', truncation=True, padding=True, max_length=512)
    pred = model(**inputs)
    pred_class = torch.argmax(pred.logits, dim=1)
    class_labels = {0: 'negative', 1: 'neutral', 2: 'positive'}
    sentiment = class_labels[pred_class.item()]
    return sentiment


batch_tweets = [
    "I love programming!",
    "I hate bugs.",
    "Debugging is okay."
]

tweets = []
for tweet in batch_tweets:
    sentiment = sentiment_analysis(tweet)
    tweets.append((tweet, sentiment))

print(tweets)

dataset = load_dataset('mteb/tweet_sentiment_extraction')

print(dataset["train"][0])


df = pd.DataFrame(dataset['train'])
print(df.head(10))

def tokenize_function(examples):
    return tokenizer(examples['text'], padding='max_length', truncation=True, max_length=512)

tokenized_datasets = dataset.map(tokenize_function, batched=True)

train_dataset = tokenized_datasets['train'].shuffle(seed=124).select(range(500))
eval_dataset = tokenized_datasets['test'].shuffle(seed=124).select(range(100))

df = pd.DataFrame(train_dataset)
print(df.head(10))

