// Content script to extract YouTube comments
(function() {
  'use strict';

  // Extract comments from the page
  function extractComments() {
    const comments = [];
    const commentElements = document.querySelectorAll('ytd-comment-thread-renderer');
    
    commentElements.forEach((commentEl) => {
      try {
        // Get main comment text
        const textElement = commentEl.querySelector('#content-text');
        if (textElement) {
          const text = textElement.innerText.trim();
          if (text) {
            comments.push(text);
          }
        }
        
        // Get replies (optional, but good for completeness)
        const replyElements = commentEl.querySelectorAll('ytd-comment-renderer #content-text');
        replyElements.forEach((replyEl) => {
          const replyText = replyEl.innerText.trim();
          if (replyText && replyText !== text) { // Avoid duplicating main comment
            comments.push(replyText);
          }
        });
      } catch (e) {
        console.error('Error extracting comment:', e);
      }
    });
    
    return comments;
  }

  // Listen for messages from popup
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'extractComments') {
      const comments = extractComments();
      sendResponse({ comments: comments, count: comments.length });
    }
    return true; // Keep message channel open for async response
  });

  console.log('YouTube Sentiment Analyzer: Content script loaded');
})();
