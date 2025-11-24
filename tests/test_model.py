"""
PHASE 7 - Tests du Modèle ML
Tests de performance, cas limites, et temps d'inférence
"""
import pytest
import pandas as pd
import numpy as np
import joblib
import time
from pathlib import Path
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix

# Add parent directory to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.model_manager import ModelManager


class TestModelPerformance:
    """Tests de performance du modèle sur le test set"""
    
    @pytest.fixture(scope="class")
    def model_manager(self):
        """Load model once for all tests"""
        manager = ModelManager()
        manager.load_models()
        return manager
    
    @pytest.fixture(scope="class")
    def test_data(self):
        """Load test dataset"""
        test_path = Path("data/processed/test.csv")
        if not test_path.exists():
            pytest.skip("Test dataset not found. Run prepare_dataset.py first.")
        
        df = pd.read_csv(test_path)
        df = df.dropna(subset=["text", "label"])
        df = df[df["text"].str.strip() != ""]
        return df
    
    def test_model_loaded(self, model_manager):
        """Test 1.1: Vérifier que le modèle est chargé"""
        assert model_manager.is_loaded(), "Model should be loaded"
        assert model_manager.model is not None, "Model object should exist"
        assert model_manager.vectorizer is not None, "Vectorizer should exist"
    
    def test_accuracy_on_test_set(self, model_manager, test_data):
        """Test 1.2: Vérifier accuracy ≥ 80% sur test set"""
        X_test = test_data["text"].tolist()
        y_test = test_data["label"].values
        
        predictions, confidences = model_manager.predict_batch(X_test)
        accuracy = accuracy_score(y_test, predictions)
        
        print(f"\n📊 Test Set Performance:")
        print(f"   Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        
        assert accuracy >= 0.80, f"Accuracy {accuracy:.4f} is below 80% threshold"
    
    def test_f1_score_per_class(self, model_manager, test_data):
        """Test 1.3: Vérifier F1-score > 0.75 par classe"""
        X_test = test_data["text"].tolist()
        y_test = test_data["label"].values
        
        predictions, _ = model_manager.predict_batch(X_test)
        f1_per_class = f1_score(y_test, predictions, average=None, labels=[-1, 0, 1])
        f1_macro = f1_score(y_test, predictions, average='macro')
        
        print(f"\n📊 F1-Scores:")
        print(f"   Negative (-1): {f1_per_class[0]:.4f}")
        print(f"   Neutral (0):   {f1_per_class[1]:.4f}")
        print(f"   Positive (1):  {f1_per_class[2]:.4f}")
        print(f"   Macro Average: {f1_macro:.4f}")
        
        for i, label in enumerate([-1, 0, 1]):
            assert f1_per_class[i] > 0.75, f"F1-score for class {label} is {f1_per_class[i]:.4f}, below 0.75 threshold"
    
    def test_confusion_matrix(self, model_manager, test_data):
        """Test 1.4: Afficher la matrice de confusion"""
        X_test = test_data["text"].tolist()
        y_test = test_data["label"].values
        
        predictions, _ = model_manager.predict_batch(X_test)
        cm = confusion_matrix(y_test, predictions, labels=[-1, 0, 1])
        
        print(f"\n📊 Confusion Matrix:")
        print(f"   Predicted:  Neg    Neu    Pos")
        print(f"   Negative: {cm[0][0]:5d}  {cm[0][1]:5d}  {cm[0][2]:5d}")
        print(f"   Neutral:  {cm[1][0]:5d}  {cm[1][1]:5d}  {cm[1][2]:5d}")
        print(f"   Positive: {cm[2][0]:5d}  {cm[2][1]:5d}  {cm[2][2]:5d}")
        
        # Matrice doit exister
        assert cm.shape == (3, 3), "Confusion matrix should be 3x3"
    
    def test_classification_report(self, model_manager, test_data):
        """Test 1.5: Rapport de classification complet"""
        X_test = test_data["text"].tolist()
        y_test = test_data["label"].values
        
        predictions, _ = model_manager.predict_batch(X_test)
        report = classification_report(
            y_test, predictions, 
            target_names=["Negative", "Neutral", "Positive"],
            digits=4
        )
        
        print(f"\n📊 Classification Report:")
        print(report)


class TestModelEdgeCases:
    """Tests des cas limites"""
    
    @pytest.fixture(scope="class")
    def model_manager(self):
        """Load model once for all tests"""
        manager = ModelManager()
        manager.load_models()
        return manager
    
    def test_very_short_text(self, model_manager):
        """Test 2.1: Texte très court (1-3 mots)"""
        short_texts = [
            "Good",
            "Bad!",
            "OK",
            "Love it",
            "Hate this",
            "Meh"
        ]
        
        predictions, confidences = model_manager.predict_batch(short_texts)
        
        print(f"\n📝 Short Text Predictions:")
        for text, pred, conf in zip(short_texts, predictions, confidences):
            label = model_manager.get_sentiment_label(pred)
            print(f"   '{text}' → {label} (conf: {conf:.3f})")
        
        # Tous doivent avoir une prédiction
        assert len(predictions) == len(short_texts), "Should predict for all short texts"
        assert all(p in [-1, 0, 1] for p in predictions), "All predictions should be valid"
    
    def test_very_long_text(self, model_manager):
        """Test 2.2: Texte très long (>500 mots)"""
        long_text = " ".join([
            "This is an amazing video tutorial that really helped me understand the concept.",
            "The explanation is clear, concise, and very well structured.",
            "I appreciate the effort put into making this content.",
            "The examples provided are relevant and easy to follow.",
            "I would definitely recommend this to anyone learning this topic."
        ] * 50)  # Répéter 50 fois pour faire un très long texte
        
        predictions, confidences = model_manager.predict_batch([long_text])
        
        print(f"\n📝 Long Text Prediction:")
        print(f"   Text length: {len(long_text)} characters, {len(long_text.split())} words")
        print(f"   Prediction: {model_manager.get_sentiment_label(predictions[0])}")
        print(f"   Confidence: {confidences[0]:.3f}")
        
        assert len(predictions) == 1, "Should predict for long text"
        assert predictions[0] in [-1, 0, 1], "Prediction should be valid"
    
    def test_emojis_only(self, model_manager):
        """Test 2.3: Texte avec emojis"""
        emoji_texts = [
            "😊😍🥰",
            "😡😠🤬",
            "😐😑",
            "This is great! 👍 😊",
            "Terrible video 👎 😞",
            "It's okay I guess 🤷"
        ]
        
        predictions, confidences = model_manager.predict_batch(emoji_texts)
        
        print(f"\n📝 Emoji Text Predictions:")
        for text, pred, conf in zip(emoji_texts, predictions, confidences):
            label = model_manager.get_sentiment_label(pred)
            print(f"   '{text}' → {label} (conf: {conf:.3f})")
        
        assert len(predictions) == len(emoji_texts), "Should predict for emoji texts"
        assert all(p in [-1, 0, 1] for p in predictions), "All predictions should be valid"
    
    def test_mixed_languages(self, model_manager):
        """Test 2.4: Langues mélangées"""
        mixed_texts = [
            "This is great! C'est magnifique!",
            "Bad video muy malo",
            "Tres bien very good excelente",
            "I love this j'adore ça",
            "Horrible terrible malo"
        ]
        
        predictions, confidences = model_manager.predict_batch(mixed_texts)
        
        print(f"\n📝 Mixed Language Predictions:")
        for text, pred, conf in zip(mixed_texts, predictions, confidences):
            label = model_manager.get_sentiment_label(pred)
            print(f"   '{text}' → {label} (conf: {conf:.3f})")
        
        assert len(predictions) == len(mixed_texts), "Should predict for mixed language texts"
    
    def test_special_characters(self, model_manager):
        """Test 2.5: Caractères spéciaux et ponctuation"""
        special_texts = [
            "!!!AMAZING!!!",
            "WTF??? This is terrible!!!",
            "...okay...",
            "@user #hashtag https://example.com great video",
            "$$$ money money $$$"
        ]
        
        predictions, confidences = model_manager.predict_batch(special_texts)
        
        print(f"\n📝 Special Characters Predictions:")
        for text, pred, conf in zip(special_texts, predictions, confidences):
            label = model_manager.get_sentiment_label(pred)
            print(f"   '{text}' → {label} (conf: {conf:.3f})")
        
        assert len(predictions) == len(special_texts), "Should handle special characters"
    
    def test_empty_string(self, model_manager):
        """Test 2.6: Chaîne vide (devrait gérer gracieusement)"""
        empty_texts = ["", "   ", "\n\t"]
        
        try:
            predictions, confidences = model_manager.predict_batch(empty_texts)
            print(f"\n📝 Empty String Predictions: {len(predictions)} predictions")
            # Si ça passe, c'est OK (le modèle gère les chaînes vides)
        except Exception as e:
            print(f"\n📝 Empty strings correctly rejected: {e}")
            # C'est aussi acceptable de rejeter les chaînes vides


class TestModelInference:
    """Tests du temps d'inférence"""
    
    @pytest.fixture(scope="class")
    def model_manager(self):
        """Load model once for all tests"""
        manager = ModelManager()
        manager.load_models()
        return manager
    
    def test_inference_time_50_comments(self, model_manager):
        """Test 3.1: Temps d'inférence < 100ms pour 50 commentaires"""
        comments = [
            "This is a test comment for inference time measurement."
        ] * 50
        
        start_time = time.time()
        predictions, confidences = model_manager.predict_batch(comments)
        inference_time = (time.time() - start_time) * 1000  # ms
        
        print(f"\n⏱️  Inference Time (50 comments):")
        print(f"   Time: {inference_time:.2f} ms")
        print(f"   Per comment: {inference_time/50:.2f} ms")
        
        assert inference_time < 100, f"Inference time {inference_time:.2f}ms exceeds 100ms threshold"
    
    def test_inference_time_1_comment(self, model_manager):
        """Test 3.2: Temps d'inférence pour 1 commentaire"""
        comments = ["This is a single test comment."]
        
        start_time = time.time()
        predictions, confidences = model_manager.predict_batch(comments)
        inference_time = (time.time() - start_time) * 1000  # ms
        
        print(f"\n⏱️  Inference Time (1 comment):")
        print(f"   Time: {inference_time:.2f} ms")
        
        assert inference_time < 50, f"Single comment inference {inference_time:.2f}ms exceeds 50ms"
    
    def test_inference_time_200_comments(self, model_manager):
        """Test 3.3: Temps d'inférence pour 200 commentaires (max batch)"""
        comments = [
            f"Test comment number {i} for batch inference testing."
            for i in range(200)
        ]
        
        start_time = time.time()
        predictions, confidences = model_manager.predict_batch(comments)
        inference_time = (time.time() - start_time) * 1000  # ms
        
        print(f"\n⏱️  Inference Time (200 comments):")
        print(f"   Time: {inference_time:.2f} ms")
        print(f"   Per comment: {inference_time/200:.2f} ms")
        
        # Pour 200 commentaires, on autorise 400ms max (scalabilité)
        assert inference_time < 400, f"Inference time {inference_time:.2f}ms exceeds 400ms for 200 comments"
    
    def test_inference_scalability(self, model_manager):
        """Test 3.4: Vérifier que l'inférence scale linéairement"""
        batch_sizes = [1, 10, 50, 100, 200]
        times = []
        
        print(f"\n⏱️  Inference Scalability:")
        for size in batch_sizes:
            comments = [f"Test comment {i}" for i in range(size)]
            
            start_time = time.time()
            predictions, confidences = model_manager.predict_batch(comments)
            inference_time = (time.time() - start_time) * 1000
            times.append(inference_time)
            
            print(f"   {size:3d} comments: {inference_time:6.2f} ms ({inference_time/size:.3f} ms/comment)")
        
        # Le temps par commentaire ne devrait pas exploser
        time_per_comment = [t/s for t, s in zip(times, batch_sizes)]
        avg_time = np.mean(time_per_comment)
        max_time = np.max(time_per_comment)
        
        print(f"\n   Average: {avg_time:.3f} ms/comment")
        print(f"   Max:     {max_time:.3f} ms/comment")
        
        # Le max ne devrait pas être 3x la moyenne (vérifier scalabilité)
        assert max_time < avg_time * 3, "Inference time does not scale linearly"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
