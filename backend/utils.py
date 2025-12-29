from math import pow
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


def calculate_emi(principal: float, annual_rate_percent: float, months: int) -> float:
    r = annual_rate_percent / 12.0 / 100.0
    if r == 0:
        return principal / months
    emi = principal * r * pow((1 + r), months) / (pow((1 + r), months) - 1)
    return emi


_analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(text: str) -> str:
    if not text:
        return "neutral"
    s = _analyzer.polarity_scores(text)
    if s["compound"] <= -0.3:
        return "negative"
    if s["compound"] >= 0.3:
        return "positive"
    return "neutral"
