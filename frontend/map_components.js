/**
 * UI Components for India Map Visualization
 * Reusable components for statistics, rankings, and data display
 */

/**
 * Create a statistics card component
 */
function createStatCard(title, value, icon, trend = null) {
    const card = document.createElement('div');
    card.className = 'stat-card';

    const iconEl = document.createElement('div');
    iconEl.className = 'stat-icon';
    iconEl.innerHTML = icon;

    const content = document.createElement('div');
    content.className = 'stat-content';

    const titleEl = document.createElement('div');
    titleEl.className = 'stat-title';
    titleEl.textContent = title;

    const valueEl = document.createElement('div');
    valueEl.className = 'stat-value';
    valueEl.textContent = value;

    content.appendChild(titleEl);
    content.appendChild(valueEl);

    if (trend) {
        const trendEl = document.createElement('div');
        trendEl.className = `stat-trend ${trend > 0 ? 'positive' : 'negative'}`;
        trendEl.innerHTML = `${trend > 0 ? '↑' : '↓'} ${Math.abs(trend)}%`;
        content.appendChild(trendEl);
    }

    card.appendChild(iconEl);
    card.appendChild(content);

    return card;
}

/**
 * Create state ranking list component
 */
function createStateRankingList(states, title, isTopPerformers = true) {
    const container = document.createElement('div');
    container.className = 'ranking-container';

    const header = document.createElement('h4');
    header.className = 'ranking-title';
    header.innerHTML = `<i class="fas fa-${isTopPerformers ? 'trophy' : 'chart-line'}"></i> ${title}`;

    const list = document.createElement('div');
    list.className = 'ranking-list';

    states.forEach((state, index) => {
        const item = document.createElement('div');
        item.className = 'ranking-item';

        const rank = document.createElement('div');
        rank.className = 'ranking-rank';
        rank.textContent = state.rank || (index + 1);

        const name = document.createElement('div');
        name.className = 'ranking-name';
        name.textContent = state.state;

        const value = document.createElement('div');
        value.className = 'ranking-value';
        value.textContent = formatNumber(state.total || state.total_enrollment);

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
 * Create enrollment legend component
 */
function createEnrollmentLegend(minValue, maxValue) {
    const legend = document.createElement('div');
    legend.className = 'enrollment-legend';

    const title = document.createElement('div');
    title.className = 'legend-title';
    title.innerHTML = '<i class="fas fa-palette"></i> Enrollment Density';

    const gradient = document.createElement('div');
    gradient.className = 'legend-gradient';

    const labels = document.createElement('div');
    labels.className = 'legend-labels';

    const minLabel = document.createElement('span');
    minLabel.textContent = formatNumber(minValue);

    const maxLabel = document.createElement('span');
    maxLabel.textContent = formatNumber(maxValue);

    labels.appendChild(minLabel);
    labels.appendChild(maxLabel);

    legend.appendChild(title);
    legend.appendChild(gradient);
    legend.appendChild(labels);

    return legend;
}

/**
 * Create age distribution chart component
 */
function createAgeDistributionChart(ageData) {
    const container = document.createElement('div');
    container.className = 'age-distribution-container';

    const title = document.createElement('h4');
    title.className = 'chart-title';
    title.innerHTML = '<i class="fas fa-users"></i> Age Group Distribution';

    const chartDiv = document.createElement('div');
    chartDiv.className = 'age-chart';
    chartDiv.id = 'ageDistributionChart';

    container.appendChild(title);
    container.appendChild(chartDiv);

    // Create simple bar chart using divs
    const total = ageData.age_0_5 + ageData.age_5_17 + ageData.age_18_plus;

    const groups = [
        { label: '0-5 years', value: ageData.age_0_5, color: '#ff6600' },
        { label: '5-17 years', value: ageData.age_5_17, color: '#ff9933' },
        { label: '18+ years', value: ageData.age_18_plus, color: '#ffcc66' }
    ];

    groups.forEach(group => {
        const bar = document.createElement('div');
        bar.className = 'age-bar';

        const label = document.createElement('div');
        label.className = 'age-label';
        label.textContent = group.label;

        const barContainer = document.createElement('div');
        barContainer.className = 'age-bar-container';

        const barFill = document.createElement('div');
        barFill.className = 'age-bar-fill';
        barFill.style.width = `${(group.value / total) * 100}%`;
        barFill.style.backgroundColor = group.color;

        const percentage = document.createElement('div');
        percentage.className = 'age-percentage';
        percentage.textContent = `${((group.value / total) * 100).toFixed(1)}%`;

        barContainer.appendChild(barFill);
        bar.appendChild(label);
        bar.appendChild(barContainer);
        bar.appendChild(percentage);

        chartDiv.appendChild(bar);
    });

    return container;
}

/**
 * Create statistics summary panel
 */
function createStatisticsSummary(stats) {
    const panel = document.createElement('div');
    panel.className = 'statistics-summary-panel';

    const cards = [
        createStatCard(
            'Total Enrollment',
            formatNumber(stats.total_enrollment),
            '<i class="fas fa-users"></i>'
        ),
        createStatCard(
            'Total States',
            stats.total_states,
            '<i class="fas fa-map"></i>'
        ),
        createStatCard(
            'Average per State',
            formatNumber(stats.average_per_state),
            '<i class="fas fa-chart-bar"></i>'
        ),
        createStatCard(
            'Highest Enrollment',
            formatNumber(stats.max_enrollment),
            '<i class="fas fa-arrow-up"></i>'
        )
    ];

    cards.forEach(card => panel.appendChild(card));

    return panel;
}

/**
 * Format number with commas
 */
function formatNumber(num) {
    if (num === null || num === undefined) return '0';
    return Math.round(num).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

/**
 * Create loading spinner
 */
function createLoadingSpinner(message = 'Loading...') {
    const spinner = document.createElement('div');
    spinner.className = 'map-loading-spinner';
    spinner.innerHTML = `
        <div class="spinner-icon"></div>
        <div class="spinner-text">${message}</div>
    `;
    return spinner;
}
