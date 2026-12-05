from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

app = FastAPI(title="Sentiment API")
analyzer = SentimentIntensityAnalyzer()
Instrumentator().instrument(app).expose(app)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/sentiment")
def sentiment(text: str):
    score = analyzer.polarity_scores(text)["compound"]
    label = "positive" if score > 0.05 else "negative" if score < -0.05 else "neutral"
    return {"sentiment": label, "score": score}


@app.get("/api/load")
def load(n: int = 300000):
    # CPU burn for HPA demo
    s = 0
    for i in range(n):
        s += i * i
    return {"done": True}
