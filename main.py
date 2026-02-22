from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import re
import random
import statistics

app = FastAPI(title="Brian AI Lite Tool")

templates = Jinja2Templates(directory="templates")

# -------------------------
# AI DETECTOR
# -------------------------

def ai_detector(text):
    sentences = re.split(r'[.!?]', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    if len(sentences) < 3:
        return {"error": "Text too short to analyze"}

    words = re.findall(r'\w+', text.lower())

    # 1️⃣ Sentence Length Analysis
    lengths = [len(s.split()) for s in sentences]
    avg_length = sum(lengths) / len(lengths)
    variation = statistics.pstdev(lengths)

    # 2️⃣ Vocabulary Diversity
    unique_ratio = len(set(words)) / len(words)

    # 3️⃣ Repetition Score
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1

    repetition_ratio = sum(1 for v in word_freq.values() if v > 3) / len(word_freq)

    # 4️⃣ Stopword Density
    stopwords = {
        "the","is","in","and","to","of","it","that","this","for","on","with",
        "as","was","are","be","by","an","at","from"
    }
    stopword_count = sum(1 for word in words if word in stopwords)
    stopword_density = stopword_count / len(words)

    # 5️⃣ Burstiness Score
    burstiness = variation / avg_length if avg_length != 0 else 0

    # --------------------------
    # Scoring Logic
    # --------------------------
    score = 0

    # Low burstiness = AI-like
    if burstiness < 0.25:
        score += 25

    # Medium sentence length = AI-like
    if 12 <= avg_length <= 22:
        score += 20

    # Low vocabulary diversity = AI-like
    if unique_ratio < 0.45:
        score += 20

    # Low repetition = AI-like
    if repetition_ratio < 0.05:
        score += 15

    # High stopword density = AI-like
    if stopword_density > 0.45:
        score += 20

    if score >= 60:
        classification = "Highly Likely AI-generated"
    elif score >= 40:
        classification = "Possibly AI-generated"
    else:
        classification = "Likely Human-written"

    return {
        "ai_score": score,
        "avg_sentence_length": round(avg_length, 2),
        "sentence_variation": round(variation, 2),
        "burstiness": round(burstiness, 2),
        "unique_word_ratio": round(unique_ratio, 2),
        "repetition_ratio": round(repetition_ratio, 2),
        "stopword_density": round(stopword_density, 2),
        "classification": classification
    }

# -------------------------
# HUMANIZER
# -------------------------

def humanizer(text):
    contractions = {
        "do not": "don't",
        "cannot": "can't",
        "will not": "won't",
        "is not": "isn't",
        "are not": "aren't",
        "it is": "it's",
        "I am": "I'm"
    }

    for key, value in contractions.items():
        text = re.sub(key, value, text, flags=re.IGNORECASE)

    fillers = ["Honestly, ", "Well, ", "To be honest, ", "You know, ", ""]

    sentences = re.split(r'([.!?])', text)
    combined = []

    for i in range(0, len(sentences)-1, 2):
        sentence = sentences[i].strip()
        punct = sentences[i+1]

        if random.random() > 0.5:
            sentence = random.choice(fillers) + sentence

        combined.append(sentence + punct)

    return " ".join(combined)


# -------------------------
# ROUTES
# -------------------------

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/process", response_class=HTMLResponse)
def process(request: Request, text: str = Form(...)):
    detection = ai_detector(text)
    humanized = humanizer(text)

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "text": text,
            "detection": detection,
            "humanized": humanized
        }
    )