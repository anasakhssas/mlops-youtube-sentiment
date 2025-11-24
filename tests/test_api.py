"""
PHASE 7 - Tests de l'API
Tests des endpoints, gestion d'erreurs, et temps de réponse
"""
import pytest
import requests
import time
from typing import Optional


API_BASE_URL = "http://localhost:7860"  # Change to 8000 for dev API


class TestAPIHealth:
    """Tests du endpoint /health"""
    
    def test_health_endpoint_exists(self):
        """Test 1.1: Endpoint /health existe"""
        response = requests.get(f"{API_BASE_URL}/health")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    def test_health_endpoint_response_structure(self):
        """Test 1.2: Structure de la réponse /health"""
        response = requests.get(f"{API_BASE_URL}/health")
        data = response.json()
        
        print(f"\n🏥 Health Response: {data}")
        
        assert "status" in data, "Response should contain 'status'"
        assert "model_loaded" in data, "Response should contain 'model_loaded'"
        assert "vectorizer_loaded" in data, "Response should contain 'vectorizer_loaded'"
    
    def test_health_models_loaded(self):
        """Test 1.3: Modèles sont chargés"""
        response = requests.get(f"{API_BASE_URL}/health")
        data = response.json()
        
        assert data["status"] == "healthy", f"Status should be 'healthy', got '{data['status']}'"
        assert data["model_loaded"] is True, "Model should be loaded"
        assert data["vectorizer_loaded"] is True, "Vectorizer should be loaded"
    
    def test_health_response_time(self):
        """Test 1.4: Temps de réponse /health < 50ms"""
        start = time.time()
        response = requests.get(f"{API_BASE_URL}/health")
        response_time = (time.time() - start) * 1000
        
        print(f"\n⏱️  Health endpoint response time: {response_time:.2f} ms")
        
        assert response_time < 50, f"Response time {response_time:.2f}ms exceeds 50ms"


class TestAPIPrediction:
    """Tests du endpoint /predict_batch"""
    
    def test_predict_batch_single_comment(self):
        """Test 2.1: Prédiction avec 1 commentaire"""
        payload = {
            "comments": ["This is an amazing video!"]
        }
        
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        print(f"\n📊 Single Comment Prediction:")
        print(f"   Text: {data['predictions'][0]['text']}")
        print(f"   Sentiment: {data['predictions'][0]['sentiment_label']}")
        print(f"   Confidence: {data['predictions'][0]['confidence']:.3f}")
        
        assert "predictions" in data, "Response should contain 'predictions'"
        assert len(data["predictions"]) == 1, "Should have 1 prediction"
    
    def test_predict_batch_multiple_comments(self):
        """Test 2.2: Prédiction avec plusieurs commentaires"""
        payload = {
            "comments": [
                "I love this video!",
                "This is terrible content",
                "It's okay I guess"
            ]
        }
        
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        data = response.json()
        
        print(f"\n📊 Batch Predictions:")
        for pred in data["predictions"]:
            print(f"   '{pred['text'][:30]}...' → {pred['sentiment_label']} (conf: {pred['confidence']:.3f})")
        
        assert len(data["predictions"]) == 3, "Should have 3 predictions"
        assert data["total_comments"] == 3, "Total comments should be 3"
    
    def test_predict_batch_statistics(self):
        """Test 2.3: Structure des statistiques"""
        payload = {
            "comments": [
                "Great!",
                "Terrible!",
                "Okay",
                "Love it!",
                "Hate this"
            ]
        }
        
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        data = response.json()
        
        stats = data["statistics"]
        print(f"\n📊 Statistics:")
        print(f"   Positive: {stats['positive_count']} ({stats['positive_percentage']}%)")
        print(f"   Neutral:  {stats['neutral_count']} ({stats['neutral_percentage']}%)")
        print(f"   Negative: {stats['negative_count']} ({stats['negative_percentage']}%)")
        print(f"   Inference time: {stats['inference_time_ms']} ms")
        print(f"   Avg confidence: {stats['average_confidence']}")
        
        assert "positive_count" in stats
        assert "neutral_count" in stats
        assert "negative_count" in stats
        assert "inference_time_ms" in stats
        assert "average_confidence" in stats
        
        # Vérifier que les pourcentages somment à 100%
        total_pct = stats["positive_percentage"] + stats["neutral_percentage"] + stats["negative_percentage"]
        assert abs(total_pct - 100.0) < 0.01, f"Percentages should sum to 100%, got {total_pct}%"
    
    def test_predict_batch_small_size(self):
        """Test 2.4: Petit batch (5 commentaires)"""
        payload = {
            "comments": [f"Test comment {i}" for i in range(5)]
        }
        
        start = time.time()
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        response_time = (time.time() - start) * 1000
        
        print(f"\n⏱️  Small batch (5) response time: {response_time:.2f} ms")
        
        assert response.status_code == 200
        assert response_time < 200, f"Response time {response_time:.2f}ms exceeds 200ms"
    
    def test_predict_batch_medium_size(self):
        """Test 2.5: Batch moyen (50 commentaires)"""
        payload = {
            "comments": [f"Test comment number {i} for batch testing" for i in range(50)]
        }
        
        start = time.time()
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        response_time = (time.time() - start) * 1000
        
        data = response.json()
        inference_time = data["statistics"]["inference_time_ms"]
        
        print(f"\n⏱️  Medium batch (50) response time:")
        print(f"   Total: {response_time:.2f} ms")
        print(f"   Inference only: {inference_time:.2f} ms")
        
        assert response.status_code == 200
        assert response_time < 500, f"Response time {response_time:.2f}ms exceeds 500ms"
    
    def test_predict_batch_large_size(self):
        """Test 2.6: Large batch (200 commentaires - max)"""
        payload = {
            "comments": [f"Test comment {i}" for i in range(200)]
        }
        
        start = time.time()
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        response_time = (time.time() - start) * 1000
        
        data = response.json()
        
        print(f"\n⏱️  Large batch (200) response time: {response_time:.2f} ms")
        
        assert response.status_code == 200
        assert len(data["predictions"]) == 200
        assert response_time < 1000, f"Response time {response_time:.2f}ms exceeds 1000ms"


class TestAPIErrorHandling:
    """Tests de la gestion d'erreurs"""
    
    def test_empty_batch(self):
        """Test 3.1: Batch vide doit retourner erreur"""
        payload = {"comments": []}
        
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        
        print(f"\n❌ Empty batch status: {response.status_code}")
        
        # Devrait retourner 400 ou 422 (validation error)
        assert response.status_code in [400, 422], f"Expected 400/422, got {response.status_code}"
    
    def test_invalid_json(self):
        """Test 3.2: JSON invalide doit retourner erreur"""
        response = requests.post(
            f"{API_BASE_URL}/predict_batch",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        print(f"\n❌ Invalid JSON status: {response.status_code}")
        
        assert response.status_code in [400, 422], f"Expected 400/422, got {response.status_code}"
    
    def test_missing_comments_field(self):
        """Test 3.3: Champ 'comments' manquant"""
        payload = {"wrong_field": ["test"]}
        
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        
        print(f"\n❌ Missing field status: {response.status_code}")
        
        assert response.status_code in [400, 422], f"Expected 400/422, got {response.status_code}"
    
    def test_too_large_batch(self):
        """Test 3.4: Batch trop grand (>200 commentaires)"""
        payload = {
            "comments": [f"Test {i}" for i in range(201)]
        }
        
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        
        print(f"\n❌ Too large batch status: {response.status_code}")
        
        # Devrait rejeter (validation Pydantic)
        assert response.status_code in [400, 422], f"Expected 400/422, got {response.status_code}"
    
    def test_non_string_comments(self):
        """Test 3.5: Commentaires non-string"""
        payload = {
            "comments": [123, None, {"text": "test"}]
        }
        
        response = requests.post(f"{API_BASE_URL}/predict_batch", json=payload)
        
        print(f"\n❌ Non-string comments status: {response.status_code}")
        
        assert response.status_code in [400, 422], f"Expected 400/422, got {response.status_code}"
    
    def test_cors_headers(self):
        """Test 3.6: CORS headers présents (pour extension Chrome)"""
        response = requests.options(f"{API_BASE_URL}/predict_batch")
        
        print(f"\n🌐 CORS headers:")
        for header in ["Access-Control-Allow-Origin", "Access-Control-Allow-Methods"]:
            value = response.headers.get(header, "Not present")
            print(f"   {header}: {value}")
        
        # Pour Chrome extension, CORS doit être configuré
        assert "Access-Control-Allow-Origin" in response.headers


class TestAPIDocumentation:
    """Tests de la documentation API"""
    
    def test_swagger_ui_accessible(self):
        """Test 4.1: Swagger UI accessible"""
        response = requests.get(f"{API_BASE_URL}/")
        
        print(f"\n📚 Swagger UI status: {response.status_code}")
        
        assert response.status_code == 200
        assert "swagger" in response.text.lower() or "openapi" in response.text.lower()
    
    def test_openapi_json_accessible(self):
        """Test 4.2: OpenAPI JSON accessible"""
        response = requests.get(f"{API_BASE_URL}/openapi.json")
        
        print(f"\n📚 OpenAPI JSON status: {response.status_code}")
        
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "paths" in data


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "-s"])
