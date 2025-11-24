"""
PHASE 7 - Tests d'Intégration
Tests du flux complet Extension → API → Résultats
"""
import pytest
import requests
import time
import json


class TestLocalIntegration:
    """Tests d'intégration avec API locale"""
    
    LOCAL_API = "http://localhost:7860"
    
    def test_full_flow_local(self):
        """Test 1.1: Flux complet avec API locale"""
        print(f"\n🔄 Testing full flow with LOCAL API...")
        
        # Étape 1: Vérifier que l'API est disponible
        print(f"   Step 1: Health check...")
        response = requests.get(f"{self.LOCAL_API}/health")
        assert response.status_code == 200, "API should be running"
        data = response.json()
        assert data["status"] == "healthy", "API should be healthy"
        print(f"   ✓ API is healthy")
        
        # Étape 2: Simuler extraction de commentaires (comme extension Chrome)
        print(f"   Step 2: Simulating comment extraction...")
        mock_comments = [
            "This tutorial is absolutely amazing! Thank you so much!",
            "I dont understand anything, waste of time",
            "Pretty good explanation, could be better though",
            "Best video on this topic! 😊👍",
            "Terrible quality, cant hear anything 😡",
            "Its okay I guess",
            "Love this channel! Keep it up!",
            "Why so many ads? Annoying!",
            "Clear and concise, exactly what I needed",
            "Meh, nothing special"
        ]
        print(f"   ✓ Extracted {len(mock_comments)} comments")
        
        # Étape 3: Envoyer à l'API
        print(f"   Step 3: Sending to API...")
        start = time.time()
        response = requests.post(
            f"{self.LOCAL_API}/predict_batch",
            json={"comments": mock_comments}
        )
        response_time = (time.time() - start) * 1000
        
        assert response.status_code == 200, "API should accept comments"
        data = response.json()
        print(f"   ✓ API responded in {response_time:.2f} ms")
        
        # Étape 4: Vérifier les résultats
        print(f"   Step 4: Analyzing results...")
        assert len(data["predictions"]) == len(mock_comments), "Should predict all comments"
        
        stats = data["statistics"]
        print(f"\n   📊 Results:")
        print(f"      Positive: {stats['positive_count']} ({stats['positive_percentage']:.1f}%)")
        print(f"      Neutral:  {stats['neutral_count']} ({stats['neutral_percentage']:.1f}%)")
        print(f"      Negative: {stats['negative_count']} ({stats['negative_percentage']:.1f}%)")
        print(f"      Avg confidence: {stats['average_confidence']:.3f}")
        print(f"      Inference time: {stats['inference_time_ms']:.2f} ms")
        
        # Étape 5: Vérifier la cohérence
        print(f"   Step 5: Checking consistency...")
        for pred in data["predictions"][:3]:  # Afficher 3 premiers
            print(f"      '{pred['text'][:50]}...' → {pred['sentiment_label']} (conf: {pred['confidence']:.3f})")
        
        print(f"\n   ✅ Full flow completed successfully!")
    
    def test_performance_local(self):
        """Test 1.2: Performance avec API locale"""
        print(f"\n⏱️  Testing performance with LOCAL API...")
        
        # Test avec différentes tailles de batch
        batch_sizes = [1, 10, 50, 100]
        
        for size in batch_sizes:
            comments = [f"Test comment {i} for performance testing" for i in range(size)]
            
            start = time.time()
            response = requests.post(
                f"{self.LOCAL_API}/predict_batch",
                json={"comments": comments}
            )
            total_time = (time.time() - start) * 1000
            
            assert response.status_code == 200
            data = response.json()
            inference_time = data["statistics"]["inference_time_ms"]
            
            print(f"   Batch {size:3d}: {total_time:6.2f} ms total, {inference_time:6.2f} ms inference")


class TestProductionIntegration:
    """Tests d'intégration avec API production (Hugging Face)"""
    
    PROD_API = "https://YOUR_USERNAME-youtube-sentiment-api.hf.space"
    
    def test_production_api_available(self):
        """Test 2.1: API production est accessible"""
        print(f"\n🌐 Testing PRODUCTION API availability...")
        print(f"   URL: {self.PROD_API}")
        
        try:
            response = requests.get(f"{self.PROD_API}/health", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✓ Production API is healthy")
                print(f"      Status: {data['status']}")
                print(f"      Models loaded: {data['model_loaded']}")
                assert data["status"] == "healthy"
            else:
                pytest.skip(f"Production API returned status {response.status_code}")
        except requests.exceptions.RequestException as e:
            pytest.skip(f"Production API not available: {e}")
    
    def test_production_vs_local_consistency(self):
        """Test 2.2: Cohérence entre API locale et production"""
        print(f"\n🔄 Testing consistency between LOCAL and PRODUCTION APIs...")
        
        test_comments = [
            "This is amazing!",
            "I hate this",
            "Its okay"
        ]
        
        # Appel API locale
        try:
            local_response = requests.post(
                f"{TestLocalIntegration.LOCAL_API}/predict_batch",
                json={"comments": test_comments},
                timeout=5
            )
            local_data = local_response.json()
            local_predictions = [p["sentiment"] for p in local_data["predictions"]]
            print(f"   Local predictions: {local_predictions}")
        except Exception as e:
            pytest.skip(f"Local API not available: {e}")
        
        # Appel API production
        try:
            prod_response = requests.post(
                f"{self.PROD_API}/predict_batch",
                json={"comments": test_comments},
                timeout=10
            )
            prod_data = prod_response.json()
            prod_predictions = [p["sentiment"] for p in prod_data["predictions"]]
            print(f"   Production predictions: {prod_predictions}")
        except Exception as e:
            pytest.skip(f"Production API not available: {e}")
        
        # Vérifier cohérence
        assert local_predictions == prod_predictions, "Predictions should be consistent between local and production"
        print(f"   ✅ Predictions are consistent!")


class TestEdgeCaseIntegration:
    """Tests d'intégration avec cas limites"""
    
    API = "http://localhost:7860"
    
    def test_extreme_batch_sizes(self):
        """Test 3.1: Tailles de batch extrêmes"""
        print(f"\n📏 Testing extreme batch sizes...")
        
        # 1 seul commentaire
        response = requests.post(f"{self.API}/predict_batch", json={"comments": ["Test"]})
        assert response.status_code == 200
        print(f"   ✓ Single comment: OK")
        
        # 200 commentaires (max)
        large_batch = [f"Comment {i}" for i in range(200)]
        response = requests.post(f"{self.API}/predict_batch", json={"comments": large_batch})
        assert response.status_code == 200
        print(f"   ✓ Max batch (200): OK")
        
        # 201 commentaires (devrait échouer)
        oversized_batch = [f"Comment {i}" for i in range(201)]
        response = requests.post(f"{self.API}/predict_batch", json={"comments": oversized_batch})
        assert response.status_code in [400, 422]
        print(f"   ✓ Oversized batch (201): Correctly rejected")
    
    def test_special_content_integration(self):
        """Test 3.2: Contenu spécial dans le flux complet"""
        print(f"\n🎭 Testing special content...")
        
        special_comments = [
            "😊😍🥰",  # Emojis only
            "This is AMAZING!!! 🎉🎊🎈",  # Mixed
            "wtf... this is terrible 😡",  # Lowercase + emoji
            "@user #hashtag https://example.com check this out",  # Mentions, hashtags, URLs
            "   ",  # Whitespace only
        ]
        
        response = requests.post(
            f"{self.API}/predict_batch",
            json={"comments": special_comments}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Special content processed")
            print(f"   Predictions: {len(data['predictions'])}")
            
            for i, pred in enumerate(data["predictions"]):
                print(f"      {i+1}. {pred['sentiment_label']} (conf: {pred['confidence']:.3f})")
        else:
            print(f"   ⚠️  Special content partially rejected (status {response.status_code})")
    
    def test_rapid_fire_requests(self):
        """Test 3.3: Requêtes rapides successives"""
        print(f"\n⚡ Testing rapid-fire requests...")
        
        num_requests = 5
        comments = ["Test comment for rapid fire"]
        
        start = time.time()
        for i in range(num_requests):
            response = requests.post(
                f"{self.API}/predict_batch",
                json={"comments": comments}
            )
            assert response.status_code == 200, f"Request {i+1} failed"
        
        total_time = (time.time() - start) * 1000
        avg_time = total_time / num_requests
        
        print(f"   {num_requests} requests in {total_time:.2f} ms")
        print(f"   Average: {avg_time:.2f} ms per request")
        print(f"   ✓ API handles rapid requests")


class TestErrorRecovery:
    """Tests de récupération d'erreurs"""
    
    API = "http://localhost:7860"
    
    def test_invalid_request_recovery(self):
        """Test 4.1: Récupération après requête invalide"""
        print(f"\n🔧 Testing error recovery...")
        
        # Envoyer requête invalide
        print(f"   Sending invalid request...")
        response = requests.post(f"{self.API}/predict_batch", json={"comments": []})
        assert response.status_code in [400, 422]
        print(f"   ✓ Invalid request rejected")
        
        # Vérifier que l'API fonctionne toujours
        print(f"   Sending valid request...")
        response = requests.post(f"{self.API}/predict_batch", json={"comments": ["Test"]})
        assert response.status_code == 200
        print(f"   ✓ API recovered successfully")
    
    def test_multiple_error_handling(self):
        """Test 4.2: Gestion de plusieurs erreurs consécutives"""
        print(f"\n🔧 Testing multiple error handling...")
        
        invalid_requests = [
            {"comments": []},  # Empty
            {"wrong_field": ["test"]},  # Wrong field
            {"comments": [123, 456]},  # Non-string
        ]
        
        for i, payload in enumerate(invalid_requests, 1):
            response = requests.post(f"{self.API}/predict_batch", json=payload)
            assert response.status_code in [400, 422], f"Error {i} should be caught"
            print(f"   ✓ Error {i} handled correctly")
        
        # Vérifier récupération
        response = requests.post(f"{self.API}/predict_batch", json={"comments": ["Test"]})
        assert response.status_code == 200
        print(f"   ✓ API still functional after multiple errors")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
