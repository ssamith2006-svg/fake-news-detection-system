// Switch Input tabs between Text and URL
function switchTab(tabId) {
    // Toggle active tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    event.currentTarget.classList.add('active');
    
    // Toggle active content divs
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
    document.getElementById(tabId).classList.add('active');
}

// Show Toast Alerts
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) return;
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const icon = type === 'success' ? 'fa-circle-check' : 'fa-triangle-exclamation';
    toast.innerHTML = `
        <i class="fa-solid ${icon}"></i>
        <span>${message}</span>
    `;
    
    container.appendChild(toast);
    
    // Auto dismiss after 3.5 seconds
    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s forwards reverse cubic-bezier(0.1, 0.8, 0.25, 1)';
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

// Submits inputs for classification
function submitAnalysis() {
    const activeTab = document.querySelector('.tab-content.active').id;
    const model = document.getElementById('model-selector').value;
    
    const wrapper = document.getElementById('result-wrapper');
    const placeholder = wrapper.querySelector('.placeholder-state');
    const loading = wrapper.querySelector('.loading-state');
    const result = wrapper.querySelector('.result-state');
    
    // Reset view states
    wrapper.classList.remove('empty');
    placeholder.classList.add('hidden');
    result.classList.add('hidden');
    loading.classList.remove('hidden');
    
    let endpoint = '';
    let payload = {};
    
    if (activeTab === 'text-tab') {
        const text = document.getElementById('news-text').value.strip ? document.getElementById('news-text').value.strip() : document.getElementById('news-text').value.trim();
        if (text.length < 15) {
            showToast('Please enter at least 15 characters of news body text.', 'error');
            resetWrapperState();
            return;
        }
        endpoint = '/predict';
        payload = { news_text: text, model_name: model };
    } else {
        const url = document.getElementById('news-url').value.strip ? document.getElementById('news-url').value.strip() : document.getElementById('news-url').value.trim();
        if (!url) {
            showToast('Please enter a valid HTTP/HTTPS URL link.', 'error');
            resetWrapperState();
            return;
        }
        endpoint = '/predict-url';
        payload = { url: url, model_name: model };
    }
    
    // Perform AJAX Request
    fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(err => { throw new Error(err.error || 'Server classification error') });
        }
        return response.json();
    })
    .then(data => {
        // Switch loader to results card
        loading.classList.add('hidden');
        result.classList.remove('hidden');
        
        // Render Text Values
        document.getElementById('res-model-badge').innerText = model.replace('_', ' ').toUpperCase();
        
        const resCard = document.getElementById('res-card');
        const verdict = document.getElementById('res-verdict');
        const desc = document.getElementById('res-description');
        const resIcon = document.getElementById('res-icon');
        const gaugeBar = document.getElementById('gauge-bar-fill');
        const gaugeVal = document.getElementById('gauge-value');
        const urlDetails = document.getElementById('url-details-container');
        
        // Handle URL Meta Card display
        if (data.url_title) {
            urlDetails.classList.remove('hidden');
            document.getElementById('extracted-title').innerText = data.url_title;
            document.getElementById('extracted-preview').innerText = data.extracted_text_preview;
        } else {
            urlDetails.classList.add('hidden');
        }
        
        // Setup Verdict Colors & Icons
        resCard.className = 'result-card'; // reset classes
        gaugeBar.className.baseVal = 'gauge-bar'; // reset classes
        
        if (data.prediction === 'Real News') {
            resCard.classList.add('real');
            verdict.innerText = 'REAL NEWS';
            desc.innerText = 'The article structure and linguistic characteristics closely resemble verified reporting patterns.';
            resIcon.className = 'fa-solid fa-circle-check';
            gaugeBar.classList.add('real-color');
        } else {
            resCard.classList.add('fake');
            verdict.innerText = 'FAKE NEWS';
            desc.innerText = 'The linguistic attributes show patterns consistent with misinformation, heavy sensationalism, or fabricated narratives.';
            resIcon.className = 'fa-solid fa-circle-xmark';
            gaugeBar.classList.add('fake-color');
        }
        
        // Animate SVG Gauge percentage progress
        const score = Math.round(data.confidence * 100);
        gaugeVal.innerText = `${score}%`;
        
        // Circumference is 440 (2 * PI * r = 2 * 3.14159 * 70 = 439.82)
        const offset = 440 - (440 * data.confidence);
        setTimeout(() => {
            gaugeBar.style.strokeDashoffset = offset;
        }, 100);
        
        showToast('Classification completed successfully!');
    })
    .catch(err => {
        showToast(err.message, 'error');
        resetWrapperState();
    });
}

function resetWrapperState() {
    const wrapper = document.getElementById('result-wrapper');
    const placeholder = wrapper.querySelector('.placeholder-state');
    const loading = wrapper.querySelector('.loading-state');
    const result = wrapper.querySelector('.result-state');
    
    wrapper.classList.add('empty');
    placeholder.classList.remove('hidden');
    loading.classList.add('hidden');
    result.classList.add('hidden');
}

// Copy prediction report text to clipboard
function copyResult() {
    const verdict = document.getElementById('res-verdict').innerText;
    const model = document.getElementById('res-model-badge').innerText;
    const score = document.getElementById('gauge-value').innerText;
    
    const reportText = `[VeriNews Classifier Report]\nVerdict: ${verdict}\nConfidence Level: ${score}\nAlgorithm Model: ${model}\nEvaluated at: ${new Date().toLocaleString()}`;
    
    navigator.clipboard.writeText(reportText)
    .then(() => showToast('Prediction report copied to clipboard!'))
    .catch(() => showToast('Failed to copy text.', 'error'));
}

// Filter History Logs Table rows dynamically
function filterHistoryTable() {
    const query = document.getElementById('history-search').value.toLowerCase();
    const rows = document.querySelectorAll('#history-tbody tr');
    let matches = 0;
    
    rows.forEach(row => {
        const text = row.innerText.toLowerCase();
        if (text.includes(query)) {
            row.style.display = '';
            matches++;
        } else {
            row.style.display = 'none';
        }
    });
    
    const tableWrapper = document.getElementById('history-tbody');
    const emptyWrapper = document.getElementById('history-empty-wrapper');
    
    if (matches === 0 && tableWrapper) {
        if (!emptyWrapper && query !== '') {
            showToast('No matching records found.', 'error');
        }
    }
}

// Clear prediction database logs
function clearAllHistory() {
    if (!confirm('Are you absolutely sure you want to clear all prediction history records? This cannot be undone.')) {
        return;
    }
    
    fetch('/clear-history', { method: 'POST' })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            showToast('History records cleared successfully!');
            // Reload page after a delay to update view
            setTimeout(() => location.reload(), 1000);
        }
    })
    .catch(() => showToast('Failed to wipe records.', 'error'));
}
