# Hugging Face Spaces Deployment Guide

## Step 1: Create a Hugging Face Account
1. Go to https://huggingface.co/
2. Sign up / Log in
3. Verify your email

## Step 2: Create a New Space
1. Go to https://huggingface.co/spaces
2. Click "Create new Space"
3. Fill in:
   - **Space name**: `youtube-sentiment-api` (or your choice)
   - **License**: MIT
   - **SDK**: Docker
   - **Visibility**: Public (or Private if you prefer)
4. Click "Create Space"

## Step 3: Clone Your Space Repository
```bash
# Install git-lfs first (if not already installed)
# On Windows: download from https://git-lfs.github.com/

# Clone your space
git clone https://huggingface.co/spaces/YOUR_USERNAME/youtube-sentiment-api
cd youtube-sentiment-api
```

## Step 4: Copy Files to Your Space
Copy these files from your project to the cloned space directory:
```
youtube-sentiment-api/
├── app_api.py
├── Dockerfile
├── requirements-prod.txt
├── README.md (rename README_HF.md to README.md)
├── models/
│   ├── best_model.joblib
│   └── vectorizer.joblib
└── src/
    ├── __init__.py
    └── api/
        ├── __init__.py
        ├── schemas.py
        └── model_manager.py
```

## Step 5: Push to Hugging Face
```bash
cd youtube-sentiment-api

# Add all files
git add .

# Commit
git commit -m "Initial deployment: YouTube Sentiment API"

# Push to Hugging Face
git push
```

## Step 6: Wait for Build
- Hugging Face will automatically build your Docker image
- Check the "Logs" tab on your Space page
- Build takes 3-5 minutes typically
- Once "Running", your API is live!

## Step 7: Test Your Deployed API
```bash
# Replace YOUR_USERNAME with your HF username
export API_URL="https://YOUR_USERNAME-youtube-sentiment-api.hf.space"

# Test health endpoint
curl $API_URL/health

# Test prediction
curl -X POST $API_URL/predict_batch \
  -H "Content-Type: application/json" \
  -d '{"comments": ["This video is great!", "I dont like this", "Its okay"]}'
```

## Step 8: Update Chrome Extension
1. Open `chrome-extension/popup.js`
2. Update `DEFAULT_API_URL`:
```javascript
const DEFAULT_API_URL = 'https://YOUR_USERNAME-youtube-sentiment-api.hf.space';
```
3. Reload extension in Chrome (`chrome://extensions/` → click reload button)
4. Test on YouTube!

## Troubleshooting

### Build Fails
- Check Logs tab on Hugging Face Space
- Verify all files are committed and pushed
- Ensure models/ directory contains .joblib files

### API Returns 503
- Models not loaded → check logs for errors
- Model files might be too large (HF has limits)
- Try git-lfs for large files: `git lfs track "*.joblib"`

### CORS Errors in Extension
- Already configured in app_api.py (`allow_origins=["*"]`)
- If still issues, check browser console for specific error

## Notes
- Free tier has rate limits
- For production, consider HF Pro for better performance
- Models are loaded on startup (takes ~10-30 seconds)

## Alternative: Deploy with requirements.txt in Git LFS
If models are too large for git push:
```bash
# Initialize git-lfs
git lfs install

# Track large files
git lfs track "*.joblib"
git add .gitattributes
git commit -m "Track large files with LFS"

# Now push normally
git add models/
git commit -m "Add trained models"
git push
```
