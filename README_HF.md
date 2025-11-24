---
title: YouTube Sentiment Analyzer API
emoji: 💬
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
license: mit
---

# YouTube Sentiment Analyzer API 🎬💬

ML-powered sentiment analysis API for YouTube comments using TF-IDF + Logistic Regression.

## 🚀 Features

- **Fast sentiment analysis** for YouTube comments
- **3 sentiment classes**: Positive (😊), Neutral (😐), Negative (😞)
- **Batch processing** for multiple comments at once
- **Confidence scores** for each prediction
- **RESTful API** with automatic documentation

## 📊 Model Performance

- **Accuracy**: > 80%
- **F1-Score**: > 0.75 per class
- **Inference time**: < 100ms for 50 comments

## 🔧 API Endpoints

### GET `/health`
Check API health and model status

```bash
curl https://YOUR-SPACE-URL.hf.space/health
```

### POST `/predict_batch`
Analyze sentiment for a batch of comments

```bash
curl -X POST https://YOUR-SPACE-URL.hf.space/predict_batch \
  -H "Content-Type: application/json" \
  -d '{"comments": ["This is amazing!", "I hate this", "It is okay"]}'
```

**Request body:**
```json
{
  "comments": ["comment1", "comment2", "..."]
}
```

**Response:**
```json
{
  "predictions": [
    {
      "text": "This is amazing!",
      "sentiment": 1,
      "sentiment_label": "positive",
      "confidence": 0.95
    }
  ],
  "statistics": {
    "positive_count": 1,
    "neutral_count": 0,
    "negative_count": 0,
    "positive_percentage": 100.0,
    "neutral_percentage": 0.0,
    "negative_percentage": 0.0,
    "inference_time_ms": 42.5,
    "average_confidence": 0.95
  },
  "total_comments": 1
}
```

## 🎯 Use Cases

- Analyze YouTube video comment sentiment
- Monitor audience feedback in real-time
- Identify trending sentiment patterns
- Filter comments by sentiment
- Generate sentiment reports

## 🛠️ Tech Stack

- **Framework**: FastAPI
- **ML Model**: Scikit-learn (TF-IDF + Logistic Regression)
- **Deployment**: Docker on Hugging Face Spaces
- **Frontend**: Chrome Extension

## 📦 Project Structure

```
.
├── app_api.py           # Main API application
├── Dockerfile           # Docker configuration
├── requirements-prod.txt # Production dependencies
├── models/              # Trained ML models
│   ├── best_model.joblib
│   └── vectorizer.joblib
└── src/
    └── api/
        ├── schemas.py   # Pydantic models
        └── model_manager.py  # Model loading & inference
```

## 🚀 Local Development

```bash
# Install dependencies
pip install -r requirements-prod.txt

# Run API locally
uvicorn app_api:app --host 0.0.0.0 --port 7860

# Test endpoints
curl http://localhost:7860/health
```

## 🐳 Docker Build

```bash
docker build -t youtube-sentiment-api .
docker run -p 7860:7860 youtube-sentiment-api
```

## 📝 License

MIT License - Feel free to use this project for educational purposes!

## 👥 Authors

ENSAM Rabat - INDIA - Cloud Computing & Virtualization Course

## 🔗 Links

- [Chrome Extension Repository](#)
- [Model Training Notebook](#)
- [API Documentation](https://YOUR-SPACE-URL.hf.space/)
