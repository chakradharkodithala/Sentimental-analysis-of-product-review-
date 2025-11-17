# app.py
"""
Professional, colorful, single-file Sentiment Analyzer
Now detects:
✔ Sentiment
✔ Sarcasm
✔ Irony
✔ Rating
✔ Confidence
✔ Analysis

Runs even WITHOUT GEMINI_API_KEY (mock mode)
Frontend + Backend in ONE FILE
"""

import os
import json
from flask import Flask, request, jsonify, Response
from flask_cors import CORS

# Optional Gemini SDK
try:
    import google.generativeai as genai
except:
    genai = None

app = Flask(__name__)
CORS(app)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", None)

model = None
if genai and GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name="gemini-1.5-pro",
            system_instruction="""
Return ONLY a JSON object with exactly these fields:
- sentiment: positive | neutral | negative
- is_sarcastic: true/false
- is_ironic: true/false
- rating: integer 1-10
- confidence: float 0-1
- analysis: short explanation

Detect irony (statements meaning the opposite of what is said).
DO NOT include any extra text outside JSON.
"""
        )
        print("⚡ Gemini Mode Enabled")
    except Exception as e:
        print("⚠ Gemini failed, switching to mock mode:", e)
else:
    print("🔧 Mock Mode Enabled (No API key detected)")


# ---------------- MOCK ANALYSIS (with irony) ----------------
def mock_analyze(text):
    t = text.lower()

    # Sentiment logic
    if any(w in t for w in ["bad", "terrible", "worst", "poor"]):
        sentiment = "negative"
        rating = 3
    elif any(w in t for w in ["great", "excellent", "awesome", "love"]):
        sentiment = "positive"
        rating = 9
    else:
        sentiment = "neutral"
        rating = 6

    # Sarcasm logic
    sarcastic = any(p in t for p in ["yeah right", "sure buddy", "as if"])

    # Irony logic
    ironic = (
        ("love" in t and "worst" in t) or
        ("great" in t and "terrible" in t) or
        ("amazing" in t and "disaster" in t) or
        ("perfect" in t and "useless" in t)
    )

    analysis = (
        f"Mock analysis detected sentiment={sentiment}, "
        f"sarcasm={sarcastic}, irony={ironic}."
    )

    return {
        "sentiment": sentiment,
        "is_sarcastic": sarcastic,
        "is_ironic": ironic,
        "rating": rating,
        "confidence": 0.85,
        "analysis": analysis
    }


# ---------------- FRONTEND ----------------
HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Sentiment, Sarcasm & Irony Analyzer</title>

<style>
body {
    margin: 0;
    height: 100vh;
    background: linear-gradient(135deg, #4f46e5, #ec4899, #10b981);
    background-size: 200% 200%;
    animation: gradientShift 10s ease infinite;
    font-family: 'Segoe UI', sans-serif;
    display: flex;
    justify-content: center;
    align-items: center;
}

@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.card {
    width: 90%;
    max-width: 780px;
    background: rgba(255, 255, 255, 0.18);
    backdrop-filter: blur(16px);
    border-radius: 20px;
    padding: 30px 40px;
    color: white;
    box-shadow: 0 8px 32px rgba(0,0,0,0.25);
    animation: fadeIn 1s ease;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(25px); }
    to { opacity: 1; transform: translateY(0); }
}

h1 {
    text-align: center;
    margin-bottom: 20px;
    font-size: 34px;
    font-weight: 700;
}

textarea {
    width: 100%;
    height: 140px;
    border-radius: 12px;
    border: none;
    padding: 12px;
    font-size: 16px;
    outline: none;
    background: rgba(255,255,255,0.25);
    color: #fff;
}

button {
    padding: 12px 24px;
    border-radius: 10px;
    border: none;
    background: #22d3ee;
    color: black;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    margin-top: 15px;
    transition: .2s;
}

button:hover {
    background: #06b6d4;
    transform: scale(1.06);
}

.result-box {
    margin-top: 25px;
    padding: 15px;
    background: rgba(0,0,0,0.35);
    border-radius: 12px;
    line-height: 1.6;
    display: none;
}

.highlight {
    color: #22d3ee;
    font-weight: bold;
}

</style>
</head>

<body>

<div class="card">
    <h1>Sentiment + Sarcasm + Irony Analyzer</h1>

    <textarea id="review" placeholder="Type your review... Example: 'Great job ruining my day! Absolutely amazing.'"></textarea>
    <br>
    <button onclick="analyze()">Analyze Review</button>

    <div id="result" class="result-box"></div>
</div>

<script>
function analyze() {
    const review = document.getElementById("review").value.trim();
    if (!review) return alert("Please type something.");

    fetch("/analyze_review", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({review})
    })
    .then(r => r.json())
    .then(d => {
        const r = d.result;
        document.getElementById("result").style.display = "block";
        document.getElementById("result").innerHTML = `
            <div><b>Sentiment:</b> <span class="highlight">${r.sentiment}</span></div>
            <div><b>Sarcasm:</b> ${r.is_sarcastic}</div>
            <div><b>Irony:</b> <span class="highlight">${r.is_ironic}</span></div>
            <div><b>Rating:</b> ${r.rating}/10</div>
            <div><b>Confidence:</b> ${r.confidence}</div>
            <div><b>Analysis:</b> ${r.analysis}</div>
        `;
    });
}
</script>

</body>
</html>
"""


# ---------------- ROUTES ----------------
@app.route("/")
def home():
    return Response(HTML, mimetype="text/html")


@app.route("/analyze_review", methods=["POST"])
def analyze_review():
    data = request.json
    review = data.get("review", "")

    # Try Gemini first
    if model:
        try:
            response = model.generate_content(f"Review: {review}")
            parsed = json.loads(response.text.strip())
            return jsonify({"result": parsed})
        except:
            print("⚠ Gemini failed, using mock.")

    # Fallback mock mode
    return jsonify({"result": mock_analyze(review)})


if __name__ == "__main__":
    print("🚀 Running at http://127.0.0.1:5000")
    app.run(port=5000, debug=True)
