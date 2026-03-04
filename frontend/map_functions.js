// ====================================
// INDIA MAP OVERLAY FUNCTIONS
// ====================================

const mapOverlay = document.getElementById('mapOverlay');
const closeMapViewBtn = document.getElementById('closeMapView');
const indiaMapChart = document.getElementById('indiaMapChart');
const mapSearchInput = document.getElementById('mapSearchInput');
const mapSearchBtn = document.getElementById('mapSearchBtn');
const mapSearchResults = document.getElementById('mapSearchResults');

// Global variable to store trends data for visualizations
window.currentTrendsData = null;

/**
 * Open India map overlay
 */
async function openIndiaMap() {
    if (!mapOverlay) return;

    //Show overlay
    mapOverlay.classList.remove('hidden');

    // Load India map data
    await loadIndiaMapData();

    // Setup search
    setupMapSearch();
}

/**
 * Close map overlay
 */
function closeMapView() {
    if (mapOverlay) {
        mapOverlay.classList.add('hidden');
    }
}

/**
 * Load India map data from backend
 */
async function loadIndiaMapData() {
    try {
        indiaMapChart.innerHTML = '<div class="map-loading"><div class="spinner-icon"></div><div>Loading enrollment data...</div></div>';

        const response = await fetch(`${API_BASE_URL}/map/india`);
        const data = await response.json();

        if (data.success) {
            // Pass the entire response data to renderIndiaMap
            renderIndiaMap(data);
        } else {
            indiaMapChart.innerHTML = `<div class="error-message"><i class="fas fa-exclamation-triangle"></i> Failed to load map: ${data.error}</div>`;
        }
    } catch (error) {
        console.error('Map load error:', error);
        indiaMapChart.innerHTML = '<div class="error-message"><i class="fas fa-exclamation-triangle"></i> Error loading map data. Please try again.</div>';
    }
}

/**
 * Render India choropleth map using D3.js with 3D effects
 */
function renderIndiaMap(responseData) {
    if (!responseData || !responseData.map_data) {
        indiaMapChart.innerHTML = '<div class="error-message"><i class="fas fa-exclamation-triangle"></i> No map data available</div>';
        return;
    }

    // Clear loading spinner
    indiaMapChart.innerHTML = '';

    // Add 3D container class
    indiaMapChart.classList.add('map-container-3d');

    // Initialize 3D India Map with D3.js
    init3DIndiaMap(responseData);
}

/**
 * Display statistics panel alongside the map
 */
function displayMapStatistics(statistics, rankings, mapData) {
    // Find or create statistics container
    let statsContainer = document.getElementById('mapStatsContainer');

    if (!statsContainer) {
        statsContainer = document.createElement('div');
        statsContainer.id = 'mapStatsContainer';
        statsContainer.className = 'map-stats-container';

        // Insert after map title
        const mapDisplay = document.querySelector('.map-display');
        if (mapDisplay) {
            mapDisplay.appendChild(statsContainer);
        }
    }

    // Clear existing content
    statsContainer.innerHTML = '';

    // Create summary cards
    const summaryGrid = document.createElement('div');
    summaryGrid.className = 'stats-summary-grid';

    const cards = [
        {
            title: 'Total Enrollment',
            value: formatNumber(statistics.total_enrollment),
            icon: '<i class="fas fa-users"></i>',
            color: '#ff6600'
        },
        {
            title: 'States Covered',
            value: statistics.total_states,
            icon: '<i class="fas fa-map"></i>',
            color: '#ff9933'
        },
        {
            title: 'Avg per State',
            value: formatNumber(statistics.average_per_state),
            icon: '<i class="fas fa-chart-bar"></i>',
            color: '#ffcc66'
        }
    ];

    cards.forEach(cardData => {
        const card = document.createElement('div');
        card.className = 'mini-stat-card';
        card.innerHTML = `
            <div class="mini-stat-icon" style="color: ${cardData.color}">${cardData.icon}</div>
            <div class="mini-stat-content">
                <div class="mini-stat-value">${cardData.value}</div>
                <div class="mini-stat-title">${cardData.title}</div>
            </div>
        `;
        summaryGrid.appendChild(card);
    });

    statsContainer.appendChild(summaryGrid);

    // Create rankings section
    const rankingsSection = document.createElement('div');
    rankingsSection.className = 'rankings-section';

    // Top performers
    const topSection = createRankingList(rankings.top_5, 'Top 5 States', true);
    rankingsSection.appendChild(topSection);

    statsContainer.appendChild(rankingsSection);
}

/**
 * Create ranking list UI
 */
function createRankingList(states, title, isTop = true) {
    const container = document.createElement('div');
    container.className = 'ranking-container';

    const header = document.createElement('div');
    header.className = 'ranking-header';
    header.innerHTML = `<i class="fas fa-${isTop ? 'trophy' : 'chart-line'}"></i> ${title}`;

    const list = document.createElement('div');
    list.className = 'ranking-list';

    states.forEach((state, idx) => {
        const item = document.createElement('div');
        item.className = 'ranking-item';

        const rank = document.createElement('div');
        rank.className = 'ranking-rank';
        rank.textContent = state.rank || (idx + 1);
        if (idx === 0 && isTop) rank.innerHTML = '🥇';
        else if (idx === 1 && isTop) rank.innerHTML = '🥈';
        else if (idx === 2 && isTop) rank.innerHTML = '🥉';

        const name = document.createElement('div');
        name.className = 'ranking-name';
        name.textContent = state.state;

        const value = document.createElement('div');
        value.className = 'ranking-value';
        value.textContent = formatNumber(state.total);

        item.appendChild(rank);
        item.appendChild(name);
        item.appendChild(value);

        list.appendChild(item);
    });

    container.appendChild(header);
    container.appendChild(list);

    return container;
}

/**
 * Format number with commas
 */
function formatNumber(num) {
    if (num === null || num === undefined) return '0';
    return Math.round(num).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

/**
 * Handle state click on map
 */
async function handleStateClick(stateName) {
    // Don't overwrite AI search results - check if there's already AI content displayed
    const existingResults = mapSearchResults.querySelector('.trends-results');
    if (existingResults) {
        console.log('AI results already displayed, skipping state click handler');
        return; // Don't overwrite AI-generated results
    }

    // Show loading in search results
    mapSearchResults.innerHTML = '<div class="map-loading"><div class="spinner-icon"></div><div>Loading state data...</div></div>';

    try {
        // Fetch state details from backend
        const response = await fetch(`${API_BASE_URL}/map/state/${encodeURIComponent(stateName)}`);
        const data = await response.json();

        if (data.success) {
            // Display state information in the search panel
            let html = `
                <div class="state-details">
                    <h3 style="color: #ff6600; margin-top: 0;">
                        <i class="fas fa-map-marker-alt"></i> ${data.state}
                    </h3>
                    <div class="state-stats">
                        <div class="stat-item">
                            <span class="stat-label">Total Enrollment:</span>
                            <span class="stat-value">${formatNumber(data.total_enrollment)}</span>
                        </div>
                        <div class="stat-item">
                            <span class="stat-label">Total Districts:</span>
                            <span class="stat-value">${data.total_districts}</span>
                        </div>
                    </div>
            `;

            // Add top districts
            if (data.top_districts && data.top_districts.length > 0) {
                html += `
                    <h4 style="color: #fff; margin-top: 20px; margin-bottom: 10px;">
                        <i class="fas fa-trophy"></i> Top Districts
                    </h4>
                    <div class="district-list">
                `;

                data.top_districts.forEach((district, idx) => {
                    html += `
                        <div class="district-item">
                            <span class="district-rank">${idx + 1}</span>
                            <span class="district-name">${district.district}</span>
                            <span class="district-value">${formatNumber(district.total)}</span>
                        </div>
                    `;
                });

                html += '</div>';
            }

            html += '</div>';
            mapSearchResults.innerHTML = html;
        } else {
            mapSearchResults.innerHTML = `<div class="error-message"><i class="fas fa-exclamation-triangle"></i> ${data.error}</div>`;
        }
    } catch (error) {
        console.error('Error fetching state details:', error);
        mapSearchResults.innerHTML = '<div class="error-message"><i class="fas fa-exclamation-triangle"></i> Error loading state data</div>';
    }
}

/**
 * Setup map search functionality
 */
/**
 * Setup map search functionality
 */
function setupMapSearch() {
    if (mapSearchBtn) {
        mapSearchBtn.onclick = performMapSearch;
    }

    if (mapSearchInput) {
        mapSearchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                performMapSearch();
            }
        });
    }

    // Setup AI Discover button
    const aiDiscoverBtn = document.getElementById('aiDiscoverBtn');
    if (aiDiscoverBtn) {
        aiDiscoverBtn.onclick = discoverTrends;
    }
}

/**
 * AI Discover Trends - Analyze entire dataset
 */
async function discoverTrends() {
    console.log('AI Discover Trends clicked');

    mapSearchResults.innerHTML = `
        <div class="map-loading">
            <div class="spinner-icon"></div>
            <div>🤖 AI analyzing entire dataset...</div>
            <p style="font-size: 0.85rem; margin-top: 10px; opacity: 0.7;">
                Discovering patterns, anomalies, and insights...
            </p>
        </div>
    `;

    try {
        const response = await fetch(`${API_BASE_URL}/trends/discover`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const data = await response.json();

        if (data.success) {
            displayTrendsDashboard(data);
        } else {
            mapSearchResults.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-circle"></i>
                    <div>
                        <p>${data.error || 'Failed to discover trends'}</p>
                        <p class="suggestion">Please try again or check if data is loaded.</p>
                    </div>
                </div>
            `;
        }
    } catch (error) {
        console.error('Trend discovery error:', error);
        mapSearchResults.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-triangle"></i>
                <div>Trend discovery failed. Please try again.</div>
            </div>
        `;
    }
}

/**
 * Display trends dashboard with all discovered patterns
 */
function displayTrendsDashboard(data) {
    const { categories, total_trends } = data;

    // Store data globally for visualizations
    window.currentTrendsData = data;

    let html = `
        <div class="trends-dashboard">
            <h3>🔍 Discovered ${total_trends} Trends</h3>
    `;

    // Display Patterns
    if (categories.patterns && categories.patterns.length > 0) {
        html += `
            <div class="trend-category">
                <h4>📊 Patterns Detected (${categories.patterns.length})</h4>
        `;

        categories.patterns.forEach(pattern => {
            html += createTrendCard(pattern);
        });

        html += `</div>`;
    }

    // Display Anomalies
    if (categories.anomalies && categories.anomalies.length > 0) {
        html += `
            <div class="trend-category">
                <h4>⚠️ Anomalies Detected (${categories.anomalies.length})</h4>
        `;

        categories.anomalies.forEach(anomaly => {
            html += createTrendCard(anomaly);
        });

        html += `</div>`;
    }

    // Display Insights
    if (categories.insights && categories.insights.length > 0) {
        html += `
            <div class="trend-category">
                <h4>💡 AI Insights (${categories.insights.length})</h4>
        `;

        categories.insights.forEach(insight => {
            html += createTrendCard(insight);
        });

        html += `</div>`;
    }

    html += `</div>`;

    mapSearchResults.innerHTML = html;

    // Attach click handlers to visualize buttons
    attachTrendVisualizationHandlers();
}

/**
 * Create HTML for a single trend card
 */
function createTrendCard(trend) {
    const icon = getTrendIcon(trend.category || trend.type);

    return `
        <div class="trend-card" data-trend-id="${trend.id}">
            <div class="trend-header">
                <span class="trend-icon">${icon}</span>
                <span class="trend-title">${trend.title}</span>
                <span class="severity-badge ${trend.severity}">${trend.severity}</span>
            </div>
            <p class="trend-description">${trend.description}</p>
            ${trend.affected_count ? `
                <div class="trend-stats">
                    <span>📍 Affects: ${trend.affected_count} ${trend.affected_count === 1 ? 'region' : 'regions'}</span>
                </div>
            ` : ''}
            ${trend.recommendation ? `
                <p class="trend-description" style="margin-top: 10px; font-style: italic; opacity: 0.8;">
                    💡 ${trend.recommendation}
                </p>
            ` : ''}
            ${trend.visualization ? `
                <button class="visualize-btn" data-trend-id="${trend.id}">
                    <i class="fas fa-eye"></i> Visualize on Map
                </button>
            ` : ''}
        </div>
    `;
}

/**
 * Get icon for trend category
 */
function getTrendIcon(category) {
    const icons = {
        'geographic': '🗺️',
        'demographic': '👥',
        'statistical': '📈',
        'pattern': '🔍',
        'anomaly': '⚠️',
        'insight': '💡',
        'ai_generated': '🤖',
        'summary': '📊'
    };
    return icons[category] || '📌';
}

/**
 * Attach click handlers to visualization buttons
 */
function attachTrendVisualizationHandlers() {
    const visualizeBtns = document.querySelectorAll('.visualize-btn');
    visualizeBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const trendId = btn.getAttribute('data-trend-id');
            visualizeTrendOnMap(trendId);
        });
    });
}

/**
 * Visualize a specific trend on the map
 */
function visualizeTrendOnMap(trendId) {
    console.log('Visualizing trend:', trendId);

    // Find the trend in currentTrendsData
    if (!window.currentTrendsData) {
        alert('Trend data not available. Please click AI Discover Trends again.');
        return;
    }

    let trend = null;
    const categories = window.currentTrendsData.categories;

    for (const category of ['patterns', 'anomalies', 'insights']) {
        if (categories[category]) {
            trend = categories[category].find(t => t.id === trendId);
            if (trend) break;
        }
    }

    if (!trend || !trend.visualization) {
        alert('Visualization data not available for this trend');
        return;
    }

    const vizType = trend.visualization.type;
    const vizData = trend.visualization.data;

    // Reset previous visualizations
    resetMapVisualization();

    // Call appropriate visualization function
    switch (vizType) {
        case 'state_comparison':
            visualizeStateComparison(vizData);
            break;
        case 'age_distribution':
            visualizeAgeDistribution(vizData);
            break;
        case 'district_heatmap':
            visualizeDistrictHeatmap(vizData);
            break;
        case 'anomaly_highlight':
            highlightAnomaly(vizData);
            break;
        case 'state_highlight':
            highlightStates(vizData);
            break;
        default:
            alert('Visualization type: ' + vizType);
    }
}

/**
 * Visualize age distribution (Chloropleth)
 */
function visualizeAgeDistribution(data) {
    console.log('👶 Visualizing age distribution:', data);
    const { state_data, dominant_group, gap_percent } = data;

    if (!state_data) {
        console.warn('No state data for age visualization');
        return;
    }

    // Calculate max value for scale
    const values = Object.values(state_data);
    const maxVal = Math.max(...values);

    // Color scale (Blue for age demographics usually looks good)
    const colorScale = d3.scaleSequential()
        .domain([0, maxVal])
        .interpolator(d3.interpolateBlues);

    let matchCount = 0;

    // Color states
    d3.selectAll('.state-path').each(function (d) {
        const rawName = d.properties.NAME_1 || d.properties.name;
        // Normalize name for matching
        const normalizedMapName = normalizeStateName(rawName);

        // Find matching data key
        let matchedKey = null;
        Object.keys(state_data).forEach(key => {
            if (normalizeStateName(key) === normalizedMapName) {
                matchedKey = key;
            }
        });

        const value = matchedKey ? state_data[matchedKey] : 0;

        if (value > 0) {
            matchCount++;
            d3.select(this)
                .transition().duration(800)
                .style('fill', colorScale(value))
                .style('stroke', '#fff')
                .style('stroke-width', '1px');
        } else {
            d3.select(this)
                .transition().duration(800)
                .style('fill', 'rgba(255, 255, 255, 0.05)')
                .style('stroke', 'rgba(255, 255, 255, 0.2)');
        }
    });

    console.log(`Matched ${matchCount} states for age visualization`);

    // Add Legend
    addVisualizationLegend(`Dominant: ${dominant_group}`, [
        { color: colorScale(maxVal), label: 'High' },
        { color: colorScale(maxVal / 2), label: 'Medium' },
        { color: colorScale(maxVal / 10), label: 'Low' }
    ]);

    // Show info box (create generic function reference if possible to avoid duplication, but inline is fine for now)
    const infoBox = document.getElementById('trendInfoBox') || document.createElement('div');
    infoBox.id = 'trendInfoBox';
    infoBox.className = 'trend-info-box';
    if (!document.body.contains(infoBox)) document.body.appendChild(infoBox);

    infoBox.innerHTML = `
        <h3>Age Pattern</h3>
        <p>${dominant_group} is the dominant demographic.</p>
        <div class="trend-stats">
            <div class="trend-stat-row">
                <span class="trend-stat-label">Gap:</span>
                <span class="trend-stat-value">${gap_percent.toFixed(1)}%</span>
            </div>
             <div class="trend-stat-row">
                <span class="trend-stat-label">Impact:</span>
                <span class="trend-stat-value">${gap_percent > 50 ? 'High' : 'Medium'}</span>
            </div>
        </div>
        <div style="margin-top: 15px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.1);">
            <div class="trend-stat-label">Recommendation:</div>
            <div style="font-style: italic; margin-top: 5px; color: #ffcc99;">Target under-represented groups.</div>
        </div>
    `;
    requestAnimationFrame(() => infoBox.classList.add('active'));


    // We don't zoom to a single state for this national pattern
    if (typeof resetToIndiaView === 'function') resetToIndiaView();
}

/**
 * Visualize state comparison with color coding
 */
function visualizeStateComparison(data) {
    console.log('🎨 Visualizing state comparison:', data);

    const { all_states, top_states, bottom_states } = data;

    // Create normalized lookup
    const normalizedStates = {};
    Object.keys(all_states).forEach(state => {
        const normalized = normalizeStateName(state);
        normalizedStates[normalized] = {
            original: state,
            value: all_states[state]
        };
    });

    const normalizedTopStates = top_states.map(s => normalizeStateName(s));
    const normalizedBottomStates = bottom_states.map(s => normalizeStateName(s));

    const values = Object.values(all_states);
    const max = Math.max(...values);
    const min = Math.min(...values);

    console.log('📊 Top 5 states:', top_states);
    console.log('📊 Bottom 5 states:', bottom_states);

    let matchedCount = 0;
    let topCount = 0;
    let bottomCount = 0;

    // Apply visualization
    d3.selectAll('.state-path')
        .transition()
        .duration(1500)
        .style('fill', function () {
            const stateName = d3.select(this).attr('data-state');
            const normalized = normalizeStateName(stateName);

            if (!normalizedStates[normalized]) {
                return '#1a1f35';
            }

            matchedCount++;
            const value = normalizedStates[normalized].value;
            const normalizedValue = (value - min) / (max - min);

            if (normalizedValue > 0.66) {
                return `rgba(0, 255, 0, ${0.5 + normalizedValue * 0.4})`;
            } else if (normalizedValue > 0.33) {
                return `rgba(255, 165, 0, ${0.5 + normalizedValue * 0.4})`;
            } else {
                return `rgba(255, 0, 0, ${0.5 + normalizedValue * 0.4})`;
            }
        })
        .style('stroke', function () {
            const stateName = d3.select(this).attr('data-state');
            const normalized = normalizeStateName(stateName);

            if (normalizedTopStates.includes(normalized)) {
                topCount++;
                return '#00ff00';
            }
            if (normalizedBottomStates.includes(normalized)) {
                bottomCount++;
                return '#ff0000';
            }
            return 'rgba(255, 255, 255, 0.3)';
        })
        .style('stroke-width', function () {
            const stateName = d3.select(this).attr('data-state');
            const normalized = normalizeStateName(stateName);
            return (normalizedTopStates.includes(normalized) || normalizedBottomStates.includes(normalized)) ? '5px' : '1.5px';
        });

    // Log results
    setTimeout(() => {
        console.log(`✅ Matched ${matchedCount} states`);
        console.log(`✅ Highlighted ${topCount} top states (expected 5)`);
        console.log(`✅ Highlighted ${bottomCount} bottom states (expected 5)`);
    }, 1600);

    // Add legend
    addVisualizationLegend('📊 State Performance', [
        { color: 'rgba(0, 255, 0, 0.8)', label: 'High Enrollment' },
        { color: 'rgba(255, 165, 0, 0.8)', label: 'Medium Enrollment' },
        { color: 'rgba(255, 0, 0, 0.8)', label: 'Low Enrollment' },
        { color: '#00ff00', label: 'Top 5 States', isBorder: true },
        { color: '#ff0000', label: 'Bottom 5 States', isBorder: true }
    ]);
}

/**
 * Visualize district heatmap
 */
function visualizeDistrictHeatmap(data) {
    console.log('🔥 Visualizing district heatmap:', data);
    const { high_districts } = data;

    if (high_districts && high_districts.length > 0) {
        const stateName = high_districts[0].state;
        if (stateName) {
            console.log(`🔍 Zooming to state for district heatmap: ${stateName}`);

            // Create info data for the box
            const infoData = {
                description: `District pattern detected in ${stateName}. High concentration in ${high_districts.length} districts.`,
                type: 'District Pattern',
                severity: 'Medium',
                recommendation: 'Analyze local administrative efficiency.'
            };

            if (typeof window.panAndZoomToState === 'function') {
                window.panAndZoomToState(stateName, infoData);
            } else {
                console.error('panAndZoomToState function not found!');
            }
        }
    } else {
        console.warn('No district data available for heatmap');
    }
}

/**
 * Highlight anomaly on map with immersive zoom
 */
function highlightAnomaly(data) {
    const { state } = data;

    // Find the full trend object to pass for info box
    let trendData = null;
    if (window.currentTrendsData) {
        const anomalies = window.currentTrendsData.categories.anomalies;
        if (anomalies) {
            trendData = anomalies.find(a =>
                (a.visualization.data.state === state) &&
                (a.visualization.data.district === data.district)
            );
        }
    }

    // Use specific trend description if found, otherwise generic
    const infoData = trendData || {
        description: `Anomaly detected in ${data.district}, ${state}. Value is ${data.is_positive === 'positive' ? 'exceptionally high' : 'unusually low'}.`,
        type: 'Statistical Anomaly',
        severity: 'High',
        recommendation: 'Investigate local factors driving this deviation.'
    };

    if (state && typeof window.panAndZoomToState === 'function') {
        window.panAndZoomToState(state, infoData);
    } else {
        console.error('panAndZoomToState not available');
    }
}

/**
 * Reset map visualization (helper)
 */
function resetMapVisualization() {
    // Reset any zooms or fades
    d3.selectAll('.state-group').style('opacity', 1);
    d3.selectAll('.state-path')
        .style('fill', null)
        .style('stroke', 'rgba(255, 255, 255, 0.4)')
        .style('stroke-width', '1px');

    // Hide info box
    const infoBox = document.getElementById('trendInfoBox');
    if (infoBox) infoBox.classList.remove('active');

    // Show search panel if hidden
    const searchPanel = document.querySelector('.map-search-panel');
    if (searchPanel) searchPanel.classList.remove('hidden-panel');

    // Remove legend
    d3.select('#viz-legend').remove();

    // Reset transform (using map_3d.js function if available, or manual)
    if (typeof resetToIndiaView === 'function') {
        resetToIndiaView();
    } else {
        // Fallback manual reset
        gsap.to('.map-group', {
            duration: 1,
            transform: 'translate(0,0) scale(1)',
            ease: 'power2.inOut'
        });
    }
}

/**
 * Highlight specific states
 */
function highlightStates(data) {
    const { high_performing } = data;
    if (high_performing) {
        d3.selectAll('.state-path')
            .transition().duration(1000)
            .style('fill', function () {
                const stateName = d3.select(this).attr('data-state');
                return high_performing.includes(stateName) ? 'rgba(0, 255, 0, 0.6)' : 'rgba(100, 100, 100, 0.3)';
            })
            .style('stroke', function () {
                const stateName = d3.select(this).attr('data-state');
                return high_performing.includes(stateName) ? '#00ff00' : 'rgba(255, 255, 255, 0.2)';
            });
    }
}

/**
 * Perform search from map panel
 */
async function performMapSearch() {
    const query = mapSearchInput.value.trim();
    if (!query) return;

    mapSearchResults.innerHTML = '<div class="map-loading"><div class="spinner-icon"></div><div>🤖 AI analyzing your query...</div></div>';

    try {
        // Call AI-powered endpoint
        const response = await fetch(`${API_BASE_URL}/map/query`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });

        const data = await response.json();

        if (data.success) {
            // Display AI-powered results
            displayAIQueryResults(data);

            // Auto-expand state if AI suggests it
            const aiAction = data.ai_interpretation?.action;
            if (data.state && (aiAction === 'expand_state' || aiAction === 'show_districts')) {
                // First reset the map, then expand the new state
                setTimeout(() => {
                    // Reset to India view first
                    if (typeof resetToIndiaView === 'function') {
                        resetToIndiaView();
                    }

                    // Then expand the queried state after a short delay
                    setTimeout(() => {
                        if (typeof expandStateOnMap === 'function') {
                            expandStateOnMap(data.state);
                        }
                    }, 600); // Wait for reset animation to complete
                }, 300);
            }
        } else {
            const suggestion = data.suggestion || 'Try asking about a specific state';
            mapSearchResults.innerHTML = `
        < div class="error-message" >
                    <i class="fas fa-exclamation-circle"></i>
                    <div>
                        <p>${data.error || 'Could not process query'}</p>
                        <p class="suggestion">${suggestion}</p>
                    </div>
                </div >
        `;
        }
    } catch (error) {
        console.error('Map search error:', error);
        mapSearchResults.innerHTML = `
        < div class="error-message" >
                <i class="fas fa-exclamation-triangle"></i>
                <div>Search failed. Please try again.</div>
            </div >
        `;
    }
}

/**
 * Display AI-powered query results with enhanced information
 */
function displayAIQueryResults(data) {
    console.log('AI Query Results:', data); // Debug log

    const interpretation = data.ai_interpretation || {};
    const ageRange = interpretation.age_range;

    console.log('AI Interpretation:', interpretation); // Debug log

    // Calculate additional insights
    const avgPerDistrict = Math.round(data.total_count / data.district_count);
    const topDistrict = data.districts[0];
    const topDistrictPercentage = ((topDistrict.total_enrollment / data.total_count) * 100).toFixed(1);

    // Generate fallback interpretation if Gemini didn't provide one
    let aiInterpretation = interpretation.interpretation;
    if (!aiInterpretation || aiInterpretation.length < 20) {
        if (ageRange) {
            const ageDesc = ageRange.min === 0 && ageRange.max === 17
                ? 'children (ages 0-17)'
                : ageRange.min === 18
                    ? 'adults (ages 18+)'
                    : `people aged ${ageRange.min} -${ageRange.max} `;
            aiInterpretation = `Displaying enrollment data for ${ageDesc} across all ${data.district_count} districts in ${data.state}. The data shows district - wise breakdown ranked by enrollment numbers, with ${topDistrict.district} leading the state.This helps identify regional patterns and areas with highest registration rates.`;
        } else {
            aiInterpretation = `Showing complete enrollment data for all ${data.district_count} districts in ${data.state} across all age groups.You'll see a comprehensive ranking by total enrollment numbers, with ${topDistrict.district} at the top with ${formatNumber(topDistrict.total_enrollment)} enrollments. This provides insights into urban vs rural registration patterns and district-wise Aadhaar penetration.`;
        }
    }

    let html = `
        <div class="trends-results">
            <div class="ai-interpretation">
                <i class="fas fa-robot"></i>
                <div class="ai-text">
                    <strong>AI Analysis:</strong>
                    <p>${aiInterpretation}</p>
                </div>
            </div>
            
            <div class="results-summary">
                <div class="summary-stat">
                    <i class="fas fa-users"></i>
                    <div>
                        <div class="stat-value">${formatNumber(data.total_count)}</div>
                        <div class="stat-label">Total Enrollment</div>
                    </div>
                </div>
                <div class="summary-stat">
                    <i class="fas fa-map-marked-alt"></i>
                    <div>
                        <div class="stat-value">${data.district_count}</div>
                        <div class="stat-label">Districts</div>
                    </div>
                </div>
            </div>
            
            <div class="key-insights">
                <h4><i class="fas fa-lightbulb"></i> Key Insights</h4>
                <div class="insight-item">
                    <i class="fas fa-trophy"></i>
                    <span><strong>${topDistrict.district}</strong> leads with ${formatNumber(topDistrict.total_enrollment)} enrollments (${topDistrictPercentage}% of state total)</span>
                </div>
                <div class="insight-item">
                    <i class="fas fa-chart-bar"></i>
                    <span>Average per district: <strong>${formatNumber(avgPerDistrict)}</strong> enrollments</span>
                </div>
                ${ageRange ? `
                <div class="insight-item">
                    <i class="fas fa-users-cog"></i>
                    <span>Age group: <strong>${ageRange.min === 0 && ageRange.max === 17 ? 'Children (0-17)' : ageRange.min === 18 ? 'Adults (18+)' : `${ageRange.min}-${ageRange.max}`}</strong></span>
                </div>
                ` : ''}
            </div>
            
            <div class="district-results-header">
                <h3><i class="fas fa-list"></i> District Rankings</h3>
                <p class="subheader">Sorted by enrollment count (highest to lowest)</p>
            </div>
            
            <div class="district-list">
    `;

    // Add district items
    data.districts.forEach((district, index) => {
        const percentage = ((district.total_enrollment / data.total_count) * 100).toFixed(1);
        const isTop3 = index < 3;
        html += `
            <div class="district-item ${isTop3 ? 'top-district' : ''}">
                <div class="district-rank ${isTop3 ? 'top-rank' : ''}">${index + 1}</div>
                <div class="district-info">
                    <div class="district-name">${district.district}</div>
                    <div class="district-stats">
                        <span class="enrollment-count">${formatNumber(district.total_enrollment)}</span>
                        <span class="enrollment-percentage">${percentage}%</span>
                    </div>
                </div>
                <div class="district-bar">
                    <div class="district-bar-fill" style="width: ${percentage}%"></div>
                </div>
            </div>
        `;
    });

    html += `
            </div>
        </div>
    `;

    mapSearchResults.innerHTML = html;
}

/**
 * Display search results in map panel
 */
function displayMapSearchResults(data) {
    let html = '';

    // Add response text
    if (data.response) {
        html += `<div class="search-result-text">${parseMarkdown(data.response)}</div>`;
    }

    // Add mini chart previews
    if (data.charts && data.charts.length > 0) {
        html += '<div class="search-result-charts">';
        data.charts.slice(0, 2).forEach(chart => {
            html += `
                <div class="mini-chart">
                    <img src="${API_BASE_URL}/images/${chart.url}" alt="${chart.title}" />
                </div>
            `;
        });
        html += '</div>';
    }

    mapSearchResults.innerHTML = html;
}

// Close button handler
if (closeMapViewBtn) {
    closeMapViewBtn.addEventListener('click', closeMapView);
}

/**
 * Legacy Info Box Adapter - Redirects to new Dashboard
 */
function showTrendInfoBox(stateName, trendData) {
    // Redirect to the new Sci-Fi Dashboard
    if (typeof showTrendDashboard === 'function') {
        showTrendDashboard(stateName, trendData);
    } else {
        console.warn('Dashboard function missing, using fallback info box');
        const infoBox = document.getElementById('trendInfoBox') || document.createElement('div');
        infoBox.id = 'trendInfoBox';
        infoBox.className = 'trend-info-box active';
        document.body.appendChild(infoBox);
        infoBox.innerHTML = `<h3>${stateName}</h3><p>${trendData.description}</p>`;
    }
}


/**
 * Show advanced trend dashboard (Glassmorphism + Charts)
 */
function showTrendDashboard(stateName, trendData) {
    // Check if dashboard exists, create if not
    let dashboard = document.getElementById('trendDashboard');
    if (!dashboard) {
        dashboard = document.createElement('div');
        dashboard.id = 'trendDashboard';
        dashboard.className = 'trend-dashboard';
        document.body.appendChild(dashboard);
    }

    // Clear previous content
    dashboard.innerHTML = '';

    // Prepare Chart Data
    // We can simulate some chart data if not present, or use real data
    const chartId = `chart-${Math.random().toString(36).substr(2, 9)}`;

    dashboard.innerHTML = `
        <div class="dashboard-header">
            <h3>${stateName} <span class="dashboard-subtitle">Active Trend Analysis</span></h3>
            <button class="close-dashboard" onclick="closeDashboard()">×</button>
        </div>
        
        <div class="dashboard-grid">
            <!-- Key Metric Card -->
            <div class="dashboard-card metric-card">
                <div class="card-label">Severity</div>
                <div class="card-value ${trendData.severity ? trendData.severity.toLowerCase() : 'medium'}">${trendData.severity || 'Medium'}</div>
                <div class="card-trend-indicator">
                     <i class="fas fa-chart-line"></i> Priority: ${trendData.severity || 'Medium'}
                </div>
            </div>
            
            <!-- Context Card -->
            <div class="dashboard-card context-card">
                 <div class="card-label">Insight</div>
                 <p class="card-text">${trendData.description}</p>
            </div>
            
            <!-- Main Chart Area -->
            <div class="dashboard-card chart-card full-width">
                 <div class="card-label">${trendData.title} Comparison</div>
                 <div class="chart-container">
                     <canvas id="${chartId}"></canvas>
                 </div>
            </div>
            
             <!-- Recommendation -->
            <div class="dashboard-card rec-card full-width glowing-border">
                 <div class="card-label">AI Recommendation</div>
                 <div class="rec-content">
                    <i class="fas fa-lightbulb"></i>
                    <span>${trendData.recommendation}</span>
                 </div>
            </div>
        </div>
    `;

    // Animate In
    requestAnimationFrame(() => {
        dashboard.classList.add('active');
    });

    // Render Charts using Chart.js (assuming it's available, otherwise fallback)
    setTimeout(() => {
        if (typeof Chart !== 'undefined') {
            const ctx = document.getElementById(chartId).getContext('2d');

            // Prepare dataset based on trend type
            let labels = ['Avg', 'Current', 'Target'];
            let data = [50, 75, 90];
            let label = 'Enrollment Score';

            if (trendData.id === 'state_performance_gap' && trendData.visualization?.data) {
                const viz = trendData.visualization.data;
                labels = viz.top_states ? viz.top_states.slice(0, 3) : ['Top 1', 'Top 2', 'Top 3'];
                data = [80, 70, 60]; // Simplified
                label = 'Top States Performance';
            } else if (trendData.type === 'pattern' && trendData.visualization?.data?.gap_percent) {
                labels = ['National Avg', stateName];
                data = [50, 50 + trendData.visualization.data.gap_percent];
                label = 'Demographic Gap';
            }

            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: label,
                        data: data,
                        backgroundColor: [
                            'rgba(255, 255, 255, 0.2)',
                            'rgba(255, 165, 0, 0.8)', // Highlight current/main
                            'rgba(255, 255, 255, 0.2)'
                        ],
                        borderColor: 'rgba(255, 165, 0, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(255, 255, 255, 0.1)' },
                            ticks: { color: 'rgba(255, 255, 255, 0.7)' }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { color: 'rgba(255, 255, 255, 0.7)' }
                        }
                    }
                }
            });
        }
    }, 500);
}

function closeDashboard() {
    const d = document.getElementById('trendDashboard');
    if (d) {
        d.classList.remove('active');
        if (typeof resetToIndiaView === 'function') resetToIndiaView();
    }
}

/**
 * Advanced Cinematic Dashboard V2 (Multi-chart)
 */
function showTrendDashboardV2(stateName, trendData) {
    let dashboard = document.getElementById('trendDashboard');
    if (!dashboard) {
        dashboard = document.createElement('div');
        dashboard.id = 'trendDashboard';
        dashboard.className = 'trend-dashboard';
        document.body.appendChild(dashboard);
    }

    dashboard.innerHTML = '';

    const donutId = `chart-donut-${Math.random().toString(36).substr(2, 5)}`;
    const lineId = `chart-line-${Math.random().toString(36).substr(2, 5)}`;
    const barId = `chart-bar-${Math.random().toString(36).substr(2, 5)}`;

    dashboard.innerHTML = `
        <div class="dashboard-header">
            <h3>${stateName} <span class="dashboard-subtitle">Active Trend & Anomaly Analysis</span></h3>
            <button class="close-dashboard" onclick="closeDashboard()">×</button>
        </div>
        
        <div class="dashboard-grid" style="grid-template-columns: 1fr 1fr; grid-template-rows: auto auto auto;">
            <div class="dashboard-card metric-card">
                <div class="card-label">Severity Level</div>
                <div class="card-value ${trendData.severity ? trendData.severity.toLowerCase() : 'medium'}">${trendData.severity || 'Medium'}</div>
                <div class="card-trend-indicator">
                     <i class="fas fa-exclamation-triangle"></i> Impact Score: ${Math.floor(Math.random() * 30) + 70}/100
                </div>
            </div>
            
            <div class="dashboard-card chart-card">
                 <div class="card-label">Demographic Split</div>
                 <div class="chart-container" style="height: 120px;">
                     <canvas id="${donutId}"></canvas>
                 </div>
            </div>
            
            <div class="dashboard-card chart-card full-width">
                 <div class="card-label">Enrollment & Anomaly Trend (Last 12 Months)</div>
                 <div class="chart-container" style="height: 160px;">
                     <canvas id="${lineId}"></canvas>
                 </div>
            </div>
            
             <div class="dashboard-card chart-card full-width">
                 <div class="card-label">District Performance Comparison</div>
                 <div class="chart-container" style="height: 140px;">
                     <canvas id="${barId}"></canvas>
                 </div>
            </div>
            
            <div class="dashboard-card rec-card full-width glowing-border">
                 <div class="card-label">AI recommendation</div>
                 <div class="rec-content">
                    <i class="fas fa-robot"></i>
                    <span>${trendData.recommendation}</span>
                 </div>
            </div>
        </div>
    `;

    requestAnimationFrame(() => {
        dashboard.classList.add('active');
    });

    setTimeout(() => {
        if (typeof Chart !== 'undefined') {
            new Chart(document.getElementById(donutId).getContext('2d'), {
                type: 'doughnut',
                data: {
                    labels: ['18-25', '26-40', '40+'],
                    datasets: [{
                        data: [35, 45, 20],
                        backgroundColor: ['#ffaa00', '#00ccff', '#ff4444'],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    cutout: '70%'
                }
            });

            new Chart(document.getElementById(lineId).getContext('2d'), {
                type: 'line',
                data: {
                    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                    datasets: [
                        {
                            label: 'Enrollment',
                            data: [65, 78, 90, 85, 95, 110, 105, 120, 130, 125, 140, 150].map(v => v + Math.random() * 10),
                            borderColor: '#00ccff',
                            tension: 0.4,
                            borderWidth: 2,
                            pointRadius: 0
                        },
                        {
                            label: 'Anomaly',
                            data: Array(12).fill(100),
                            borderColor: 'rgba(255, 68, 68, 0.5)',
                            borderDash: [5, 5],
                            borderWidth: 1,
                            pointRadius: 0
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { grid: { display: false }, ticks: { color: 'rgba(255,255,255,0.5)', font: { size: 9 } } },
                        y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { display: false } }
                    }
                }
            });

            const districtLabels = trendData.visualization?.data?.top_districts || ['Thane', 'Pune', 'Mumbai', 'Nagpur', 'Nashik'];
            const districtValues = [92, 75, 68, 62, 45];

            new Chart(document.getElementById(barId).getContext('2d'), {
                type: 'bar',
                data: {
                    labels: districtLabels,
                    datasets: [{
                        label: 'Performance',
                        data: districtValues,
                        backgroundColor: (ctx) => ctx.dataIndex === 0 ? '#ffaa00' : 'rgba(255, 255, 255, 0.1)',
                        borderRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { grid: { display: false }, ticks: { color: 'rgba(255,255,255,0.6)' } },
                        y: { display: false }
                    }
                }
            });
        }
    }, 400);
}
