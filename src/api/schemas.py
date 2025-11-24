from typing import List, Dict, Any
from pydantic import BaseModel, Field, validator


class CommentRequest(BaseModel):
    """Request body for /predict_batch endpoint"""
    comments: List[str] = Field(..., min_items=1, max_items=200)
    
    @validator("comments")
    def validate_comments(cls, v):
        if not v:
            raise ValueError("Comments list cannot be empty")
        # Filter out empty strings
        cleaned = [c.strip() for c in v if c and c.strip()]
        if not cleaned:
            raise ValueError("All comments are empty after cleaning")
        return cleaned


class SentimentPrediction(BaseModel):
    """Single comment prediction result"""
    text: str
    sentiment: int
    sentiment_label: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class BatchPredictionResponse(BaseModel):
    """Response for /predict_batch endpoint"""
    predictions: List[SentimentPrediction]
    statistics: Dict[str, Any]
    total_comments: int


class HealthResponse(BaseModel):
    """Response for /health endpoint"""
    status: str
    model_loaded: bool
    vectorizer_loaded: bool
