from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from collections import Counter
import time

from src.api.schemas import (
    CommentRequest,
    BatchPredictionResponse,
    SentimentPrediction,
    HealthResponse
)
from src.api.model_manager import ModelManager


app = FastAPI(
    title="YouTube Sentiment Analysis API",
    description="API for analyzing sentiment of YouTube comments using ML",
    version="1.0.0"
)

# Configure CORS to allow requests from Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your extension's origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize model manager
model_manager = ModelManager()


@app.on_event("startup")
async def startup_event():
    """Load models on startup"""
    try:
        model_manager.load_models()
    except Exception as e:
        print(f"Error loading models: {e}")


@app.get("/", response_model=dict)
async def root():
    """Root endpoint"""
    return {
        "message": "YouTube Sentiment Analysis API",
        "endpoints": {
            "/health": "GET - Check API health",
            "/predict_batch": "POST - Analyze sentiment of comments batch"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    Returns the status of the API and whether models are loaded
    """
    return HealthResponse(
        status="healthy" if model_manager.is_loaded() else "models not loaded",
        model_loaded=model_manager.is_loaded(),
        vectorizer_loaded=model_manager.is_loaded()
    )


@app.post("/predict_batch", response_model=BatchPredictionResponse)
async def predict_batch(request: CommentRequest):
    """
    Predict sentiment for a batch of comments
    
    Args:
        request: CommentRequest with list of comments
        
    Returns:
        BatchPredictionResponse with predictions and statistics
    """
    try:
        if not model_manager.is_loaded():
            raise HTTPException(status_code=503, detail="Models not loaded")
        
        comments = request.comments
        
        # Predict
        start_time = time.time()
        predictions, confidences = model_manager.predict_batch(comments)
        inference_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Build response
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
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={"detail": f"An unexpected error occurred: {str(exc)}"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
