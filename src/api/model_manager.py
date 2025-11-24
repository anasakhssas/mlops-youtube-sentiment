import os
import joblib
import numpy as np
from typing import Tuple, Any


class ModelManager:
    """Singleton class to manage model and vectorizer loading"""
    
    _instance = None
    _model = None
    _vectorizer = None
    _loaded = False
    
    MODELS_DIR = "models"
    MODEL_PATH = os.path.join(MODELS_DIR, "best_model.joblib")
    VECTORIZER_PATH = os.path.join(MODELS_DIR, "vectorizer.joblib")
    
    SENTIMENT_LABELS = {
        -1: "negative",
        0: "neutral",
        1: "positive"
    }
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelManager, cls).__new__(cls)
        return cls._instance
    
    def load_models(self) -> None:
        """Load model and vectorizer from disk"""
        if self._loaded:
            return
        
        if not os.path.exists(self.MODEL_PATH):
            raise FileNotFoundError(f"Model not found at {self.MODEL_PATH}")
        if not os.path.exists(self.VECTORIZER_PATH):
            raise FileNotFoundError(f"Vectorizer not found at {self.VECTORIZER_PATH}")
        
        self._vectorizer = joblib.load(self.VECTORIZER_PATH)
        self._model = joblib.load(self.MODEL_PATH)
        self._loaded = True
        print(f"✓ Model and vectorizer loaded successfully")
    
    def is_loaded(self) -> bool:
        return self._loaded
    
    def predict_batch(self, comments: list) -> Tuple[np.ndarray, np.ndarray]:
        """
        Predict sentiment for a batch of comments
        Returns: (predictions, probabilities)
        """
        if not self._loaded:
            raise RuntimeError("Models not loaded. Call load_models() first.")
        
        # Vectorize comments
        X = self._vectorizer.transform(comments)
        
        # Predict
        predictions = self._model.predict(X)
        
        # Get probabilities (confidence scores)
        if hasattr(self._model, "predict_proba"):
            probabilities = self._model.predict_proba(X)
            confidences = np.max(probabilities, axis=1)
        elif hasattr(self._model, "decision_function"):
            # For LinearSVC, use decision function
            decision = self._model.decision_function(X)
            if decision.ndim == 1:
                confidences = np.abs(decision)
            else:
                confidences = np.max(np.abs(decision), axis=1)
            # Normalize to 0-1 range (rough approximation)
            confidences = np.clip(confidences / (np.max(confidences) + 1e-5), 0, 1)
        else:
            # Fallback: no confidence available
            confidences = np.ones(len(predictions))
        
        return predictions, confidences
    
    def get_sentiment_label(self, sentiment: int) -> str:
        return self.SENTIMENT_LABELS.get(sentiment, "unknown")
