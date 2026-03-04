/**
 * Display enhanced search results with better formatting
 */
function displayEnhancedMapSearchResults(data, query) {
    let html = '<div class="search-results-enhanced">';

    // Add query header
    html += `
        <div class="search-query-header">
            <i class="fas fa-search"></i>
            <span>Results for: "${query}"</span>
        </div>
    `;

    // Add AI response text with better formatting
    if (data.response) {
        html += `<div class="search-response-text">${formatResponseText(data.response)}</div>`;
    }

    // Add data insights section
    if (data.detected_states && data.detected_states.length > 0) {
        html += `
            <div class="data-insights-section">
                <h4><i class="fas fa-chart-line"></i> Data Insights</h4>
                <div class="insights-grid">
                    <div class="insight-card">
                        <span class="insight-label">States Analyzed</span>
                        <span class="insight-value">${data.detected_states.length}</span>
                    </div>
                </div>
            </div>
        `;
    }

    // Add chart previews with better layout
    if (data.charts && data.charts.length > 0) {
        html += '<div class="search-charts-section">';
        html += '<h4><i class="fas fa-chart-bar"></i> Visualizations</h4>';
        html += '<div class="search-charts-grid">';

        data.charts.forEach(chart => {
            html += `
                <div class="search-chart-card">
                    <div class="chart-card-title">${chart.title || 'Visualization'}</div>
                    <div class="chart-card-image">
                        <img src="${API_BASE_URL}/images/${chart.url}" alt="${chart.title}" />
                    </div>
                </div>
            `;
        });

        html += '</div></div>';
    }

    html += '</div>';
    mapSearchResults.innerHTML = html;
}

/**
 * Format response text with markdown-like formatting
 */
function formatResponseText(text) {
    if (!text) return '';

    // Convert markdown-style formatting to HTML
    let formatted = text
        // Bold
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        // Bullet points
        .replace(/^- (.+)$/gm, '<li>$1</li>')
        // Numbers with commas
        .replace(/(\d{1,3}(?:,\d{3})+)/g, '<span class="highlight-number">$1</span>')
        // Line breaks
        .replace(/\n/g, '<br>');

    // Wrap list items
    if (formatted.includes('<li>')) {
        formatted = formatted.replace(/(<li>.*<\/li>)/s, '<ul class="formatted-list">$1</ul>');
    }

    return formatted;
}
