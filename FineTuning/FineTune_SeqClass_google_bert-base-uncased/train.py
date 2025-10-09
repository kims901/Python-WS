import torch
from transformers import BertForSequenceClassification, BertTokenizer, AdamW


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

