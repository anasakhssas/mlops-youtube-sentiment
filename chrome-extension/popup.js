// Popup script - handles UI logic and API communication
(function() {
  'use strict';

  // Configuration
  const DEFAULT_API_URL = 'http://localhost:8000';
  const PRODUCTION_API_URL = 'https://YOUR_USERNAME-youtube-sentiment-api.hf.space'; // Update with your Hugging Face Space URL
  let API_URL = DEFAULT_API_URL;
  let currentResults = null;

  // DOM Elements
  const elements = {
    analyzeBtn: document.getElementById('analyzeBtn'),
    exportBtn: document.getElementById('exportBtn'),
    darkModeToggle: document.getElementById('darkModeToggle'),
    settingsBtn: document.getElementById('settingsBtn'),
    settingsPanel: document.getElementById('settingsPanel'),
    apiUrlInput: document.getElementById('apiUrl'),
    saveSettingsBtn: document.getElementById('saveSettings'),
    statusBar: document.getElementById('statusBar'),
    statusText: document.getElementById('statusText'),
    loadingSpinner: document.getElementById('loadingSpinner'),
    statsPanel: document.getElementById('statsPanel'),
    filterPanel: document.getElementById('filterPanel'),
    commentsPanel: document.getElementById('commentsPanel'),
    commentsList: document.getElementById('commentsList'),
    errorPanel: document.getElementById('errorPanel'),
    errorMessage: document.getElementById('errorMessage'),
    retryBtn: document.getElementById('retryBtn'),
    positiveCount: document.getElementById('positiveCount'),
    neutralCount: document.getElementById('neutralCount'),
    negativeCount: document.getElementById('negativeCount'),
    positivePercent: document.getElementById('positivePercent'),
    neutralPercent: document.getElementById('neutralPercent'),
    negativePercent: document.getElementById('negativePercent'),
    totalComments: document.getElementById('totalComments'),
    avgConfidence: document.getElementById('avgConfidence'),
    processingTime: document.getElementById('processingTime')
  };

  // Initialize
  init();

  function init() {
    loadSettings();
    setupEventListeners();
    checkDarkMode();
  }

  function loadSettings() {
    chrome.storage.sync.get(['apiUrl', 'darkMode'], (result) => {
      if (result.apiUrl) {
        API_URL = result.apiUrl;
        elements.apiUrlInput.value = API_URL;
      } else {
        elements.apiUrlInput.value = DEFAULT_API_URL;
      }
      
      if (result.darkMode) {
        document.body.classList.add('dark-mode');
        elements.darkModeToggle.textContent = '☀️';
      }
    });
  }

  function saveSettings() {
    API_URL = elements.apiUrlInput.value || DEFAULT_API_URL;
    chrome.storage.sync.set({ apiUrl: API_URL }, () => {
      showStatus('Settings saved!', 'success');
      elements.settingsPanel.classList.add('hidden');
    });
  }

  function checkDarkMode() {
    chrome.storage.sync.get(['darkMode'], (result) => {
      if (result.darkMode) {
        document.body.classList.add('dark-mode');
        elements.darkModeToggle.textContent = '☀️';
      }
    });
  }

  function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    elements.darkModeToggle.textContent = isDark ? '☀️' : '🌙';
    chrome.storage.sync.set({ darkMode: isDark });
  }

  function toggleSettings() {
    elements.settingsPanel.classList.toggle('hidden');
  }

  // Event Listeners
  function setupEventListeners() {
    elements.analyzeBtn.addEventListener('click', analyzeComments);
    elements.exportBtn.addEventListener('click', exportResults);
    elements.darkModeToggle.addEventListener('click', toggleDarkMode);
    elements.settingsBtn.addEventListener('click', toggleSettings);
    elements.saveSettingsBtn.addEventListener('click', saveSettings);
    elements.retryBtn.addEventListener('click', analyzeComments);

    // Filter buttons
    document.querySelectorAll('.filter-btn').forEach(btn => {
      btn.addEventListener('click', (e) => filterComments(e.target.dataset.filter));
    });
  }

  // Main Analysis Function
  async function analyzeComments() {
    try {
      hideError();
      hideResults();
      showLoading();
      showStatus('Extracting comments from YouTube...', 'loading');

      // Get active tab
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      
      if (!tab.url.includes('youtube.com')) {
        throw new Error('Please navigate to a YouTube video page');
      }

      // Extract comments from page
      const response = await chrome.tabs.sendMessage(tab.id, { action: 'extractComments' });
      
      if (!response || !response.comments || response.comments.length === 0) {
        throw new Error('No comments found. Try scrolling down to load more comments.');
      }

      showStatus(`Found ${response.count} comments. Analyzing sentiment...`, 'loading');

      // Call API to analyze sentiment
      const results = await callSentimentAPI(response.comments);
      
      currentResults = results;
      displayResults(results);
      showStatus('Analysis complete!', 'success');
      elements.exportBtn.disabled = false;

    } catch (error) {
      console.error('Analysis error:', error);
      showError(error.message);
      showStatus('Analysis failed', 'error');
    } finally {
      hideLoading();
    }
  }

  // API Call
  async function callSentimentAPI(comments) {
    try {
      const response = await fetch(`${API_URL}/predict_batch`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ comments: comments })
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `API error: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      if (error.message.includes('fetch')) {
        throw new Error('Cannot connect to API. Make sure the API is running at ' + API_URL);
      }
      throw error;
    }
  }

  // Display Results
  function displayResults(results) {
    const stats = results.statistics;
    
    // Update statistics
    elements.positiveCount.textContent = stats.positive_count;
    elements.neutralCount.textContent = stats.neutral_count;
    elements.negativeCount.textContent = stats.negative_count;
    elements.positivePercent.textContent = `${stats.positive_percentage}%`;
    elements.neutralPercent.textContent = `${stats.neutral_percentage}%`;
    elements.negativePercent.textContent = `${stats.negative_percentage}%`;
    elements.totalComments.textContent = results.total_comments;
    elements.avgConfidence.textContent = `${(stats.average_confidence * 100).toFixed(1)}%`;
    elements.processingTime.textContent = `${stats.inference_time_ms.toFixed(0)}ms`;

    // Display comments
    displayComments(results.predictions);

    // Show panels
    elements.statsPanel.classList.remove('hidden');
    elements.filterPanel.classList.remove('hidden');
    elements.commentsPanel.classList.remove('hidden');
  }

  function displayComments(predictions, filter = 'all') {
    elements.commentsList.innerHTML = '';

    const filtered = filter === 'all' 
      ? predictions 
      : predictions.filter(p => p.sentiment_label === filter);

    if (filtered.length === 0) {
      elements.commentsList.innerHTML = '<p style="text-align: center; color: var(--text-secondary); padding: 20px;">No comments match this filter</p>';
      return;
    }

    filtered.forEach(pred => {
      const commentDiv = document.createElement('div');
      commentDiv.className = `comment-item ${pred.sentiment_label}`;
      
      const emoji = pred.sentiment === 1 ? '😊' : pred.sentiment === 0 ? '😐' : '😞';
      const sentimentText = pred.sentiment_label.charAt(0).toUpperCase() + pred.sentiment_label.slice(1);
      
      commentDiv.innerHTML = `
        <div class="comment-header">
          <span class="comment-sentiment">${emoji} ${sentimentText}</span>
          <span class="comment-confidence">${(pred.confidence * 100).toFixed(1)}%</span>
        </div>
        <div class="comment-text">${escapeHtml(pred.text)}</div>
      `;
      
      elements.commentsList.appendChild(commentDiv);
    });
  }

  // Filter Comments
  function filterComments(filter) {
    if (!currentResults) return;

    // Update active filter button
    document.querySelectorAll('.filter-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.filter === filter);
    });

    displayComments(currentResults.predictions, filter);
  }

  // Export Results
  function exportResults() {
    if (!currentResults) return;

    const stats = currentResults.statistics;
    let text = '=== YOUTUBE SENTIMENT ANALYSIS RESULTS ===\n\n';
    text += `Total Comments: ${currentResults.total_comments}\n`;
    text += `Positive: ${stats.positive_count} (${stats.positive_percentage}%)\n`;
    text += `Neutral: ${stats.neutral_count} (${stats.neutral_percentage}%)\n`;
    text += `Negative: ${stats.negative_count} (${stats.negative_percentage}%)\n`;
    text += `Average Confidence: ${(stats.average_confidence * 100).toFixed(1)}%\n`;
    text += `Processing Time: ${stats.inference_time_ms.toFixed(0)}ms\n\n`;
    text += '=== COMMENTS ===\n\n';

    currentResults.predictions.forEach((pred, idx) => {
      const sentimentText = pred.sentiment_label.toUpperCase();
      text += `${idx + 1}. [${sentimentText}] (${(pred.confidence * 100).toFixed(1)}%)\n`;
      text += `   ${pred.text}\n\n`;
    });

    navigator.clipboard.writeText(text).then(() => {
      showStatus('Results copied to clipboard!', 'success');
      setTimeout(() => showStatus('Analysis complete!', 'success'), 2000);
    });
  }

  // UI Helper Functions
  function showLoading() {
    elements.loadingSpinner.classList.remove('hidden');
  }

  function hideLoading() {
    elements.loadingSpinner.classList.add('hidden');
  }

  function showError(message) {
    elements.errorMessage.textContent = message;
    elements.errorPanel.classList.remove('hidden');
  }

  function hideError() {
    elements.errorPanel.classList.add('hidden');
  }

  function hideResults() {
    elements.statsPanel.classList.add('hidden');
    elements.filterPanel.classList.add('hidden');
    elements.commentsPanel.classList.add('hidden');
  }

  function showStatus(message, type = 'info') {
    elements.statusText.textContent = message;
    elements.statusBar.style.background = 
      type === 'success' ? 'var(--positive-color)' :
      type === 'error' ? 'var(--negative-color)' :
      type === 'loading' ? 'var(--warning-color)' :
      'var(--surface-color)';
    
    elements.statusBar.style.color = 
      type === 'info' ? 'var(--text-secondary)' : 'white';
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }
})();
