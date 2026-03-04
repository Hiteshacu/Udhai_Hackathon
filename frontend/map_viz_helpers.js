/**
 * Normalize state name for matching (removes spaces, special chars, lowercase)
 */
function normalizeStateName(name) {
    if (!name) return '';
    return name.toLowerCase().trim().replace(/[^a-z]/g, '');
}

/**
 * Add visualization legend to the map
 */
function addVisualizationLegend(title, items) {
    // Remove existing legend
    d3.select('#viz-legend').remove();

    const legend = d3.select('#indiaMapChart')
        .append('div')
        .attr('id', 'viz-legend')
        .style('position', 'absolute')
        .style('bottom', '20px')
        .style('right', '20px')
        .style('background', 'rgba(0, 0, 0, 0.9)')
        .style('padding', '15px 20px')
        .style('border-radius', '12px')
        .style('border', '2px solid rgba(255, 102, 0, 0.6)')
        .style('min-width', '220px')
        .style('z-index', '1000')
        .style('box-shadow', '0 4px 20px rgba(0, 0, 0, 0.5)');

    legend.append('div')
        .style('color', '#ff6600')
        .style('font-weight', 'bold')
        .style('margin-bottom', '12px')
        .style('font-size', '15px')
        .style('text-transform', 'uppercase')
        .style('letter-spacing', '1px')
        .text(title);

    items.forEach(item => {
        const row = legend.append('div')
            .style('display', 'flex')
            .style('align-items', 'center')
            .style('margin-bottom', '10px')
            .style('font-size', '13px');

        if (item.isBorder) {
            row.append('div')
                .style('width', '35px')
                .style('height', '4px')
                .style('background', item.color)
                .style('margin-right', '12px')
                .style('border-radius', '2px')
                .style('box-shadow', `0 0 8px ${item.color}`);
        } else {
            row.append('div')
                .style('width', '24px')
                .style('height', '24px')
                .style('background', item.color)
                .style('margin-right', '12px')
                .style('border-radius', '6px')
                .style('border', '1px solid rgba(255, 255, 255, 0.4)')
                .style('box-shadow', `0 0 10px ${item.color}`);
        }

        row.append('span')
            .style('color', 'rgba(255, 255, 255, 0.95)')
            .style('line-height', '1.4')
            .text(item.label);
    });
}
