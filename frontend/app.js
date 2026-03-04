/**
 * Frontend JavaScript for Aadhaar Trends Analyzer
 */

const API_BASE_URL = window.location.origin + '/api';

// DOM elements
const chatContainer = document.getElementById('chatContainer');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');
const trendsContainer = document.getElementById('trendsContainer');
const welcomeMessage = document.getElementById('welcomeMessage');
const loadingOverlay = document.getElementById('loadingOverlay');
const statusDot = document.getElementById('statusDot');
const statusText = document.getElementById('statusText');

// Dashboard elements
const analysisPanel = document.getElementById('analysisPanel');
const closeDashboardBtn = document.getElementById('closeDashboard');
const dashboardCharts = document.getElementById('dashboardCharts');
const splitLayout = document.querySelector('.split-layout');

// State
let isProcessing = false;
let isInitialized = false;


// Initialize app
window.addEventListener('DOMContentLoaded', async () => {
    console.log('Initializing Aadhaar Trends Analyzer...');

    // Dashboard close button
    if (closeDashboardBtn) {
        closeDashboardBtn.addEventListener('click', closeDashboard);
    }

    // Auto-resize textarea
    userInput.addEventListener('input', () => {
        userInput.style.height = 'auto';
        userInput.style.height = userInput.scrollHeight + 'px';
        sendButton.disabled = !userInput.value.trim() || isProcessing;
    });

    // Send on Enter (Shift+Enter for new line)
    userInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            if (userInput.value.trim() && !isProcessing) {
                sendMessage();
            }
        }
    });

    // Send button click
    sendButton.addEventListener('click', sendMessage);

    // Map button click - show India map overlay
    const mapButton = document.getElementById('mapButton');
    if (mapButton) {
        mapButton.addEventListener('click', openIndiaMap);
    }

    // Example query clicks
    document.querySelectorAll('.example-query').forEach(el => {
        el.addEventListener('click', () => {
            userInput.value = el.textContent.replace(/['"]/g, '');
            sendMessage();
        });
    });

    // Initialize data
    await initializeData();

    // Load suggested trends
    await loadTrends();
});
// ... (rest of the file remains same until showDashboard)

/**
 * Show Dashboard (Open Right Panel)
 */
function showDashboard(data) {
    // Display research summary as a chat message (AI response)
    if (data.response) {
        displayMessage('ai', data.response);
    }

    // Populate charts in right panel
    dashboardCharts.innerHTML = '';

    const charts = data.charts || [];

    // Add legacy single chart if no charts list
    if (charts.length === 0 && data.chart_url) {
        charts.push({
            url: data.chart_url,
            title: 'Visualization',
            type: data.chart_type
        });
    }

    charts.forEach(chart => {
        const card = document.createElement('div');
        card.className = 'chart-card';

        const title = document.createElement('h4');
        title.textContent = chart.title || 'Chart';

        const container = document.createElement('div');
        container.className = 'chart-container-inner';

        if (chart.url.endsWith('.html')) {
            const iframe = document.createElement('iframe');
            iframe.src = chart.url;
            container.appendChild(iframe);
        } else {
            const img = document.createElement('img');
            img.src = chart.url;
            img.alt = chart.title;
            container.appendChild(img);
        }

        card.appendChild(title);
        card.appendChild(container);
        dashboardCharts.appendChild(card);
    });

    // Open Split View
    if (splitLayout) {
        splitLayout.classList.add('analysis-open');
    }
    analysisPanel.classList.remove('hidden');
}

/**
 * Close Dashboard (Close Right Panel)
 */
function closeDashboard() {
    if (splitLayout) {
        splitLayout.classList.remove('analysis-open');
    }
    // Delay hiding to allow transition
    setTimeout(() => {
        analysisPanel.classList.add('hidden');
    }, 400);
}

/**
 * Initialize backend data
 */
async function initializeData() {
    try {
        loadingOverlay.classList.remove('hidden');

        // Check health first
        const healthRes = await fetch(`${API_BASE_URL}/health`);
        const health = await healthRes.json();

        if (!health.data_loaded) {
            // Initialize data
            const initRes = await fetch(`${API_BASE_URL}/init`, {
                method: 'POST'
            });
            const initData = await initRes.json();

            if (initData.success) {
                console.log('Data initialized:', initData.stats);
            }
        }

        isInitialized = true;
        updateStatus(true);

    } catch (error) {
        console.error('Initialization error:', error);
        updateStatus(false);
        displayErrorMessage('Failed to initialize. Please refresh the page.');
    } finally {
        setTimeout(() => {
            loadingOverlay.classList.add('hidden');
        }, 1000);
    }
}

/**
 * Update status indicator
 */
function updateStatus(online) {
    if (online) {
        statusDot.classList.add('online');
        statusText.textContent = 'Ready';
    } else {
        statusDot.classList.remove('online');
        statusText.textContent = 'Offline';
    }
}

/**
 * Load suggested trends
 */
async function loadTrends() {
    try {
        const response = await fetch(`${API_BASE_URL}/trends`);
        const data = await response.json();

        if (data.success && data.trends) {
            trendsContainer.innerHTML = '';

            data.trends.forEach(trend => {
                const chip = document.createElement('div');
                chip.className = 'trend-chip';
                chip.title = trend.description;
                chip.innerHTML = trend.title;
                chip.dataset.trendId = trend.id;

                chip.addEventListener('click', () => handleTrendClick(trend));

                trendsContainer.appendChild(chip);
            });
        }
    } catch (error) {
        console.error('Error loading trends:', error);
    }
}

/**
 * Handle trend chip click
 */
async function handleTrendClick(trend) {
    // Remove welcome message
    if (welcomeMessage) {
        welcomeMessage.style.display = 'none';
    }

    // Display user message
    displayMessage('user', trend.title);

    // Show typing indicator
    const typingId = showTypingIndicator();

    try {
        // Request visualization
        const response = await fetch(`${API_BASE_URL}/visualize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                trend_id: trend.id
            })
        });

        const data = await response.json();

        removeTypingIndicator(typingId);

        if (data.success) {
            if (data.is_dashboard || data.charts) {
                showDashboard(data);
            } else if (data.chart_url) {
                displayMessage('ai', trend.description, data.chart_url);
            }
        } else {
            displayMessage('ai', 'Sorry, I couldn\'t generate that visualization.');
        }

    } catch (error) {
        console.error('Error visualizing trend:', error);
        removeTypingIndicator(typingId);
        displayMessage('ai', 'An error occurred. Please try again.');
    }
}

/**
 * Send user message
 */
async function sendMessage() {
    const message = userInput.value.trim();
    if (!message || isProcessing) return;

    // Remove welcome message
    if (welcomeMessage) {
        welcomeMessage.style.display = 'none';
    }

    // Display user message
    displayMessage('user', message);

    // Clear input
    userInput.value = '';
    userInput.style.height = 'auto';
    sendButton.disabled = true;

    isProcessing = true;

    // Show typing indicator
    const typingId = showTypingIndicator();

    try {
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message })
        });

        const data = await response.json();

        removeTypingIndicator(typingId);

        if (data.success) {
            if (data.is_dashboard) {
                showDashboard(data);
            } else {
                displayMessage('ai', data.response, data.chart_url);
            }
        } else {
            displayMessage('ai', data.response || 'Sorry, I encountered an error.');
        }

    } catch (error) {
        console.error('Error sending message:', error);
        removeTypingIndicator(typingId);
        displayMessage('ai', 'An error occurred. Please try again.');
    } finally {
        isProcessing = false;
    }
}

/**
 * Show Dashboard Overlay
 */


/**
 * Simple Markdown Parser
 */
function parseMarkdown(text) {
    if (!text) return '';

    let html = text
        // Headers
        .replace(/^# (.*$)/gim, '<h1>$1</h1>')
        .replace(/^## (.*$)/gim, '<h2>$1</h2>')
        .replace(/^### (.*$)/gim, '<h3>$1</h3>')
        // Bold
        .replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>')
        // Italic
        .replace(/\*(.*?)\*/gim, '<em>$1</em>')
        // Lists
        .replace(/^\- (.*$)/gim, '<li>$1</li>')
        // Newlines to BR
        .replace(/\n/gim, '<br>');

    // Wrap lists (simple heuristic)
    // A better way would be block parsing but this is sufficient for now

    return html;
}

/**
 * Display chat message
 */
function displayMessage(role, text, chartUrl = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${role}`;

    const avatar = document.createElement('div');
    avatar.className = `message-avatar ${role}`;
    avatar.textContent = role === 'ai' ? '🤖' : '👤';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    // Use parseMarkdown for AI messages too if they contain formatting
    if (role === 'ai') {
        bubble.innerHTML = parseMarkdown(text);
    } else {
        bubble.textContent = text;
    }

    contentDiv.appendChild(bubble);

    // Add chart if provided
    if (chartUrl) {
        const chartDiv = document.createElement('div');
        chartDiv.className = 'message-chart';

        if (chartUrl.endsWith('.html')) {
            // Embedded HTML (for Plotly maps)
            const iframe = document.createElement('iframe');
            iframe.src = chartUrl;
            chartDiv.appendChild(iframe);
        } else {
            // Image
            const img = document.createElement('img');
            img.src = chartUrl;
            img.alt = 'Visualization';
            chartDiv.appendChild(img);
        }

        contentDiv.appendChild(chartDiv);
    }

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);

    chatContainer.appendChild(messageDiv);

    // Scroll to bottom
    scrollToBottom();
}

/**
 * Display error message
 */
function displayErrorMessage(text) {
    displayMessage('ai', '⚠️ ' + text);
}

/**
 * Show typing indicator
 */
function showTypingIndicator() {
    const typingId = 'typing-' + Date.now();
    const messageDiv = document.createElement('div');
    messageDiv.className = 'chat-message ai';
    messageDiv.id = typingId;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar ai';
    avatar.textContent = '🤖';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    const typingIndicator = document.createElement('div');
    typingIndicator.className = 'typing-indicator';
    typingIndicator.innerHTML = '<div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>';

    bubble.appendChild(typingIndicator);
    contentDiv.appendChild(bubble);
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);

    chatContainer.appendChild(messageDiv);
    scrollToBottom();

    return typingId;
}

/**
 * Remove typing indicator
 */
function removeTypingIndicator(typingId) {
    const element = document.getElementById(typingId);
    if (element) {
        element.remove();
    }
}

/**
 * Scroll chat to bottom
 */
function scrollToBottom() {
    setTimeout(() => {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }, 100);
}

/**
 * Format number with commas
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}
