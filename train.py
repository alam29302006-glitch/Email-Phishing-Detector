import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

# Load dataset
df = pd.read_csv("CEAS_08.csv")

# Fill missing values and combine subject + body
df["subject"] = df["subject"].fillna("")
df["body"] = df["body"].fillna("")
df["text"] = (df["subject"] + " " + df["body"]).str.strip()
df = df[df["text"] != ""]

# Balance classes (just like Project 2)
legit_df = df[df["label"] == 0]
phish_df = df[df["label"] == 1]
min_count = min(len(legit_df), len(phish_df))

balanced_df = pd.concat(
    [
        legit_df.sample(n=min_count, random_state=42),
        phish_df.sample(n=min_count, random_state=42),
    ]
).sample(frac=1, random_state=42)

print("Balanced class counts:\n", balanced_df["label"].value_counts())

X = balanced_df["text"]
y = balanced_df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# NLP Pipeline: TF-IDF + Logistic Regression
pipeline = Pipeline(
    [
        ("tfidf", TfidfVectorizer(max_features=10000, stop_words="english", ngram_range=(1, 2))),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ]
)

pipeline.fit(X_train, y_train)

preds = pipeline.predict(X_test)
print("Accuracy:", round(accuracy_score(y_test, preds), 4))
print(classification_report(y_test, preds, target_names=["Legitimate", "Phishing"]))

joblib.dump(pipeline, "email-model.joblib")
print("Saved email-model.joblib")
