"""
Production API entry point for Hugging Face Spaces deployment
Optimized for cloud deployment with minimal dependencies
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from collections import Counter
import time
import os

from src.api.schemas import (
    CommentRequest,
    BatchPredictionResponse,
    SentimentPrediction,
    HealthResponse
)
from src.api.model_manager import ModelManager


# Initialize FastAPI app
app = FastAPI(
    title="YouTube Sentiment Analysis API",
    description="ML-powered sentiment analysis for YouTube comments",
    version="1.0.0",
    docs_url="/",  # Swagger UI at root for easy access
    redoc_url="/redoc"
)

# Configure CORS for Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (Chrome extension support)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize model manager
model_manager = ModelManager()


@app.on_event("startup")
async def startup_event():
    """Load ML models on startup"""
    try:
        print("Loading ML models...")
        model_manager.load_models()
        print("✓ Models loaded successfully!")
    except Exception as e:
        print(f"❌ Error loading models: {e}")
        # Don't fail the startup, but log the error


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint for monitoring
    Returns API status and model loading state
    """
    return HealthResponse(
        status="healthy" if model_manager.is_loaded() else "models not loaded",
        model_loaded=model_manager.is_loaded(),
        vectorizer_loaded=model_manager.is_loaded()
    )


@app.post("/predict_batch", response_model=BatchPredictionResponse)
async def predict_batch(request: CommentRequest):
    """
    Analyze sentiment for a batch of YouTube comments
    
    Request body:
    {
        "comments": ["comment1", "comment2", ...]
    }
    
    Returns:
    {
        "predictions": [
            {
                "text": "comment text",
                "sentiment": 1,  # -1: negative, 0: neutral, 1: positive
                "sentiment_label": "positive",
                "confidence": 0.95
            },
            ...
        ],
        "statistics": {
            "positive_count": 10,
            "neutral_count": 5,
            "negative_count": 3,
            "positive_percentage": 55.56,
            "neutral_percentage": 27.78,
            "negative_percentage": 16.67,
            "inference_time_ms": 45.2,
            "average_confidence": 0.87
        },
        "total_comments": 18
    }
    """
    try:
        # Check if models are loaded
        if not model_manager.is_loaded():
            raise HTTPException(
                status_code=503, 
                detail="Models not loaded. Please try again in a moment."
            )
        
        comments = request.comments
        
        # Predict sentiment
        start_time = time.time()
        predictions, confidences = model_manager.predict_batch(comments)
        inference_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Build prediction results
        results = []
        for text, pred, conf in zip(comments, predictions, confidences):
            results.append(
                SentimentPrediction(
                    text=text,
                    sentiment=int(pred),
                    sentiment_label=model_manager.get_sentiment_label(int(pred)),
                    confidence=float(conf)
                )
            )
        
        # Calculate statistics
        sentiment_counts = Counter(predictions)
        total = len(predictions)
        
        statistics = {
            "positive_count": int(sentiment_counts.get(1, 0)),
            "neutral_count": int(sentiment_counts.get(0, 0)),
            "negative_count": int(sentiment_counts.get(-1, 0)),
            "positive_percentage": round((sentiment_counts.get(1, 0) / total) * 100, 2),
            "neutral_percentage": round((sentiment_counts.get(0, 0) / total) * 100, 2),
            "negative_percentage": round((sentiment_counts.get(-1, 0) / total) * 100, 2),
            "inference_time_ms": round(inference_time, 2),
            "average_confidence": round(float(confidences.mean()), 3)
        }
        
        return BatchPredictionResponse(
            predictions=results,
            statistics=statistics,
            total_comments=total
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for uncaught errors"""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Unexpected error: {str(exc)}"}
    )


# For local testing
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port)
