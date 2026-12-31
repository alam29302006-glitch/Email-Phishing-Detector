import joblib
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="EmailGuard AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

model = joblib.load("email-model.joblib")


class EmailRequest(BaseModel):
    subject: str = ""
    body: str


@app.get("/")
@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(req: EmailRequest):
    text = f"{req.subject} {req.body}".strip()
    pred = int(model.predict([text])[0])
    prob = float(model.predict_proba([text])[0][1])

    return {
        "prediction": "Phishing" if pred == 1 else "Legitimate",
        "is_phishing": bool(pred),
        "risk_score": round(prob * 100, 2),
    }
