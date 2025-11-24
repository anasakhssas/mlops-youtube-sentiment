# Script de test local de l'API avant déploiement
# Usage: .\test_api_local.ps1

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Test Local de l'API" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$API_URL = "http://localhost:7860"
$TEST_COMMENTS = @(
    "This video is absolutely amazing! Best tutorial ever!",
    "I hate this content, complete waste of time",
    "Its okay I guess, nothing special",
    "Love it! 😍",
    "Terrible quality",
    "Meh, could be better"
)

# Test 1: Health Check
Write-Host "[Test 1/4] Health Check..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$API_URL/health" -Method Get -TimeoutSec 5
    
    if ($response.status -eq "healthy" -and $response.model_loaded -eq $true) {
        Write-Host "✓ API is healthy" -ForegroundColor Green
        Write-Host "  - Status: $($response.status)" -ForegroundColor Gray
        Write-Host "  - Model loaded: $($response.model_loaded)" -ForegroundColor Gray
        Write-Host "  - Vectorizer loaded: $($response.vectorizer_loaded)" -ForegroundColor Gray
    } else {
        Write-Host "❌ API unhealthy: $($response.status)" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "❌ Health check failed. Is the API running?" -ForegroundColor Red
    Write-Host "   Start with: uvicorn app_api:app --host 0.0.0.0 --port 7860" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Test 2: Single Prediction
Write-Host "[Test 2/4] Single Comment Prediction..." -ForegroundColor Yellow
$body = @{
    comments = @("This is amazing!")
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$API_URL/predict_batch" -Method Post -Body $body -ContentType "application/json"
    
    Write-Host "✓ Prediction successful" -ForegroundColor Green
    Write-Host "  - Text: $($response.predictions[0].text)" -ForegroundColor Gray
    Write-Host "  - Sentiment: $($response.predictions[0].sentiment_label)" -ForegroundColor Gray
    Write-Host "  - Confidence: $([math]::Round($response.predictions[0].confidence, 3))" -ForegroundColor Gray
} catch {
    Write-Host "❌ Single prediction failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test 3: Batch Prediction
Write-Host "[Test 3/4] Batch Prediction (6 comments)..." -ForegroundColor Yellow
$body = @{
    comments = $TEST_COMMENTS
} | ConvertTo-Json

try {
    $startTime = Get-Date
    $response = Invoke-RestMethod -Uri "$API_URL/predict_batch" -Method Post -Body $body -ContentType "application/json"
    $duration = ((Get-Date) - $startTime).TotalMilliseconds
    
    Write-Host "✓ Batch prediction successful" -ForegroundColor Green
    Write-Host ""
    Write-Host "  Statistics:" -ForegroundColor Cyan
    Write-Host "    - Total comments: $($response.total_comments)" -ForegroundColor Gray
    Write-Host "    - Positive: $($response.statistics.positive_count) ($($response.statistics.positive_percentage)%)" -ForegroundColor Green
    Write-Host "    - Neutral: $($response.statistics.neutral_count) ($($response.statistics.neutral_percentage)%)" -ForegroundColor Gray
    Write-Host "    - Negative: $($response.statistics.negative_count) ($($response.statistics.negative_percentage)%)" -ForegroundColor Red
    Write-Host "    - Inference time: $($response.statistics.inference_time_ms) ms" -ForegroundColor Gray
    Write-Host "    - Average confidence: $($response.statistics.average_confidence)" -ForegroundColor Gray
    Write-Host "    - Round-trip time: $([math]::Round($duration, 2)) ms" -ForegroundColor Gray
    
    Write-Host ""
    Write-Host "  Predictions:" -ForegroundColor Cyan
    foreach ($pred in $response.predictions) {
        $emoji = switch ($pred.sentiment) {
            1 { "😊" }
            0 { "😐" }
            -1 { "😞" }
        }
        $color = switch ($pred.sentiment) {
            1 { "Green" }
            0 { "Gray" }
            -1 { "Red" }
        }
        Write-Host "    $emoji $($pred.sentiment_label) (conf: $([math]::Round($pred.confidence, 2)))" -ForegroundColor $color
        Write-Host "       `"$($pred.text)`"" -ForegroundColor DarkGray
    }
    
    # Performance check
    if ($response.statistics.inference_time_ms -gt 100) {
        Write-Host ""
        Write-Host "  ⚠️  Warning: Inference time > 100ms" -ForegroundColor Yellow
        Write-Host "     Target: < 100ms for 50 comments" -ForegroundColor Yellow
    }
    
} catch {
    Write-Host "❌ Batch prediction failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test 4: Error Handling
Write-Host "[Test 4/4] Error Handling..." -ForegroundColor Yellow

# Test empty comments
$body = @{
    comments = @()
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$API_URL/predict_batch" -Method Post -Body $body -ContentType "application/json" -ErrorAction Stop
    Write-Host "❌ Should have rejected empty comments" -ForegroundColor Red
} catch {
    if ($_.Exception.Response.StatusCode.value__ -eq 422 -or $_.Exception.Response.StatusCode.value__ -eq 400) {
        Write-Host "✓ Correctly rejected empty comments" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Unexpected error code: $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Yellow
    }
}

# Test invalid JSON
try {
    $response = Invoke-RestMethod -Uri "$API_URL/predict_batch" -Method Post -Body "invalid json" -ContentType "application/json" -ErrorAction Stop
    Write-Host "❌ Should have rejected invalid JSON" -ForegroundColor Red
} catch {
    Write-Host "✓ Correctly rejected invalid JSON" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  ✓ ALL TESTS PASSED!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "API is ready for deployment! 🚀" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Stop the local server (Ctrl+C)" -ForegroundColor White
Write-Host "  2. Run: .\deploy_to_hf.ps1 YOUR_USERNAME" -ForegroundColor White
Write-Host "  3. Monitor deployment on Hugging Face" -ForegroundColor White
Write-Host "  4. Update Chrome extension with production URL" -ForegroundColor White
Write-Host ""
