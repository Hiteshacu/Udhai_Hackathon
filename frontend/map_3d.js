/**
 * 3D India Map with State Boundaries and GSAP Animations
 * Uses D3.js for rendering and GSAP for smooth animations
 */

// Global variables for map state
let currentMapData = null;
let currentView = 'india'; // 'india' or 'state'
let selectedState = null;
let svg, projection, path, g, geoData;

/**
 * Initialize 3D India Map with D3.js and GSAP
 */
async function init3DIndiaMap(mapData) {
    currentMapData = mapData;

    const container = document.getElementById('indiaMapChart');
    if (!container) {
        console.error('Map container not found');
        return;
    }

    // Clear existing content
    container.innerHTML = '';

    // Create SVG container
    const width = container.clientWidth || 800;
    const height = container.clientHeight || 600;

    svg = d3.select(container)
        .append('svg')
        .attr('width', '100%')
        .attr('height', '100%')
        .attr('viewBox', `0 0 ${width} ${height}`)
        .attr('class', 'india-map-svg');

    // Create main group for transformations
    g = svg.append('g')
        .attr('class', 'map-group');

    // Setup projection for India
    projection = d3.geoMercator()
        .center([82, 23])
        .scale(width * 1.3)
        .translate([width / 2, height / 2]);

    path = d3.geoPath().projection(projection);

    // Add optimized zoom behavior for smooth pan and scroll
    const zoom = d3.zoom()
        .scaleExtent([1, 8])
        .duration(150)  // Faster zoom transitions
        .on('zoom', (event) => {
            // Use CSS transform for hardware acceleration
            g.style('transform', `translate(${event.transform.x}px, ${event.transform.y}px) scale(${event.transform.k})`);
            g.style('transform-origin', '0 0');
        });

    svg.call(zoom);

    // Load and render India map with state boundaries
    await renderIndiaMapWithBoundaries();
}

/**
 * Render India map with proper state boundaries from GeoJSON
 */
async function renderIndiaMapWithBoundaries() {
    try {
        // Load accurate GeoJSON data with real state boundaries
        const response = await fetch('data/india-states.geojson');
        geoData = await response.json();

        console.log('GeoJSON loaded:', geoData);

        // Bind data to paths
        const states = g.selectAll('.state')
            .data(geoData.features)
            .enter()
            .append('g')
            .attr('class', 'state-group')
            .attr('data-state', d => d.properties.NAME_1 || d.properties.name);

        // Add state paths
        const statePaths = states.append('path')
            .attr('class', 'state-path')
            .attr('d', path)
            .attr('fill', d => getStateColor(d.properties.NAME_1 || d.properties.name))
            .attr('stroke', 'rgba(255, 255, 255, 0.4)')
            .attr('stroke-width', 1.5)
            .style('opacity', 0)
            .on('mouseenter', handleStateHover)
            .on('mouseleave', handleStateUnhover)
            .on('click', handleStateClickForZoom)
            .on('dblclick', handleStateDoubleClick);  // Double-click to reset

        // Add state labels
        states.append('text')
            .attr('class', 'state-label')
            .attr('transform', d => {
                const centroid = path.centroid(d);
                return `translate(${centroid[0]}, ${centroid[1]})`;
            })
            .attr('text-anchor', 'middle')
            .attr('fill', '#fff')
            .attr('font-size', '10px')
            .attr('font-weight', '600')
            .attr('pointer-events', 'none')
            .style('opacity', 0)
            .text(d => {
                const name = d.properties.NAME_1 || d.properties.name || '';
                // Convert to 2-letter code
                const codes = {
                    'Andhra Pradesh': 'AP', 'Arunachal Pradesh': 'AR', 'Assam': 'AS',
                    'Bihar': 'BR', 'Chhattisgarh': 'CT', 'Goa': 'GA', 'Gujarat': 'GJ',
                    'Haryana': 'HR', 'Himachal Pradesh': 'HP', 'Jharkhand': 'JH',
                    'Karnataka': 'KA', 'Kerala': 'KL', 'Madhya Pradesh': 'MP',
                    'Maharashtra': 'MH', 'Manipur': 'MN', 'Meghalaya': 'ML',
                    'Mizoram': 'MZ', 'Nagaland': 'NL', 'Odisha': 'OR', 'Punjab': 'PB',
                    'Rajasthan': 'RJ', 'Sikkim': 'SK', 'Tamil Nadu': 'TN',
                    'Telangana': 'TG', 'Tripura': 'TR', 'Uttar Pradesh': 'UP',
                    'Uttarakhand': 'UT', 'West Bengal': 'WB', 'Delhi': 'DL',
                    'Jammu and Kashmir': 'JK', 'Ladakh': 'LA', 'Puducherry': 'PY',
                    'Chandigarh': 'CH', 'Dadra and Nagar Haveli and Daman and Diu': 'DN',
                    'Lakshadweep': 'LD', 'Andaman and Nicobar Islands': 'AN'
                };
                return codes[name] || name.substring(0, 2).toUpperCase();
            });

        // Optimized entrance animation with GSAP
        gsap.from('.state-path', {
            duration: 0.8,  // Reduced from 1.2s
            scale: 0.8,     // Less dramatic scale for smoother animation
            opacity: 0,
            stagger: 0.015,  // Slightly reduced stagger
            ease: 'power2.out',  // Simpler easing function
            transformOrigin: 'center center',
            onComplete: () => {
                gsap.to('.state-path', {
                    duration: 0.3,
                    opacity: 0.9,
                    ease: 'power2.out'
                });
            }
        });

        gsap.from('.state-label', {
            duration: 0.5,  // Reduced from 0.8s
            opacity: 0,
            scale: 0.8,     // Changed from y translation to scale
            stagger: 0.015,
            delay: 0.4,     // Reduced delay
            ease: 'power2.out',
            onComplete: () => {
                gsap.to('.state-label', {
                    duration: 0.2,
                    opacity: 0.8,
                    ease: 'power2.out'
                });
            }
        });

    } catch (error) {
        console.error('Error loading GeoJSON:', error);
        document.getElementById('indiaMapChart').innerHTML =
            '<div class="error-message"><i class="fas fa-exclamation-triangle"></i> Error loading map data</div>';
    }
}

/**
 * Get enrollment data for a state
 */
function getEnrollmentForState(stateName) {
    if (!currentMapData || !currentMapData.map_data) return 0;

    const stateData = currentMapData.map_data.states.find((s, idx) =>
        currentMapData.map_data.states[idx].toLowerCase() === stateName.toLowerCase()
    );

    if (!stateData) return 0;

    const index = currentMapData.map_data.states.indexOf(stateData);
    return currentMapData.map_data.values[index] || 0;
}

/**
 * Get color for state based on enrollment
 */
function getStateColor(stateName) {
    const enrollment = getEnrollmentForState(stateName);

    if (!enrollment || !currentMapData || !currentMapData.map_data) {
        return 'rgba(100, 100, 120, 0.6)';
    }

    // Find min and max enrollments
    const enrollments = currentMapData.map_data.values;
    const minEnroll = Math.min(...enrollments);
    const maxEnroll = Math.max(...enrollments);

    // Normalize enrollment value
    const normalized = (enrollment - minEnroll) / (maxEnroll - minEnroll);

    // Color scale: Blue (low) → Yellow → Orange → Red (high)
    if (normalized < 0.25) {
        return `rgba(59, 130, 246, ${0.6 + normalized * 0.4})`;
    } else if (normalized < 0.5) {
        return `rgba(96, 165, 250, ${0.7 + normalized * 0.3})`;
    } else if (normalized < 0.75) {
        return `rgba(251, 191, 36, ${0.7 + normalized * 0.3})`;
    } else {
        return `rgba(239, 68, 68, ${0.7 + normalized * 0.3})`;
    }
}

/**
 * Handle state hover with GSAP animation
 */
function handleStateHover(event, d) {
    const stateGroup = d3.select(event.currentTarget.parentNode);
    const statePath = d3.select(event.currentTarget);

    // Animate with GSAP
    gsap.to(statePath.node(), {
        duration: 0.3,
        attr: {
            'stroke-width': 3,
            stroke: '#ff6600'
        },
        filter: 'drop-shadow(0 8px 16px rgba(255,102,0,0.6))',
        scale: 1.05,
        transformOrigin: 'center center',
        ease: 'power2.out'
    });

    // Show tooltip
    showStateTooltip(event, d);
}

/**
 * Handle state unhover with GSAP animation
 */
function handleStateUnhover(event, d) {
    const statePath = d3.select(event.currentTarget);

    gsap.to(statePath.node(), {
        duration: 0.3,
        attr: {
            'stroke-width': 1.5,
            stroke: 'rgba(255, 255, 255, 0.4)'
        },
        filter: 'drop-shadow(0 4px 8px rgba(0,0,0,0.3))',
        scale: 1,
        ease: 'power2.out'
    });

    hideStateTooltip();
}

/**
 * Handle state click for zoom with GSAP animation
 */
async function handleStateClickForZoom(event, d) {
    if (currentView === 'state') return;

    event.stopPropagation(); // Prevent event bubbling

    selectedState = d.properties.NAME_1 || d.properties.name;
    currentView = 'state';

    // Zoom to state with GSAP
    await zoomToState(event, d);

    // Load district data
    await loadDistrictData(selectedState);
}

/**
 * Handle state double-click to reset to India view
 */
function handleStateDoubleClick(event, d) {
    event.stopPropagation(); // Prevent event bubbling
    event.preventDefault();

    if (currentView === 'state') {
        resetToIndiaView();
    }
}

/**
 * Zoom to selected state with optimized GSAP timeline
 */
async function zoomToState(event, stateData) {
    const statePath = d3.select(event.currentTarget);
    const stateGroup = d3.select(event.currentTarget.parentNode);
    const stateName = stateData.properties.NAME_1 || stateData.properties.name;

    // Create optimized GSAP timeline
    const tl = gsap.timeline();

    // Fade out other states quickly
    tl.to('.state-group:not([data-state="' + stateName + '"])', {
        duration: 0.4,  // Reduced from 0.6s
        opacity: 0.05,
        ease: 'power2.out'
    });

    // Highlight and scale selected state with hardware acceleration
    tl.to(stateGroup.node(), {
        duration: 0.5,  // Reduced from 0.8s
        scale: 4,
        transformOrigin: 'center center',
        ease: 'power2.inOut',
        force3D: true  // Enable hardware acceleration
    }, '-=0.2');

    tl.to(statePath.node(), {
        duration: 0.5,  // Reduced from 0.8s
        attr: {
            stroke: '#ff6600',
            'stroke-width': 4
        },
        filter: 'drop-shadow(0 12px 24px rgba(255,102,0,0.8))',
        ease: 'power2.inOut'
    }, '-=0.5');

    // Show back button
    showBackButton();
}

/**
 * Load district data for state and render districts
 */
async function loadDistrictData(stateName) {
    try {
        // Load district GeoJSON
        const response = await fetch('data/india-districts.geojson');
        const districtData = await response.json();

        // Filter districts for the selected state
        const stateDistricts = districtData.features.filter(d =>
            (d.properties.NAME_1 || d.properties.state) === stateName
        );

        console.log(`Found ${stateDistricts.length} districts for ${stateName}`);

        // Render districts
        await renderDistrictsInState(stateDistricts, stateName);

        // Also load enrollment data from backend
        const enrollmentResponse = await fetch(`${API_BASE_URL}/map/state/${encodeURIComponent(stateName)}`);
        const enrollmentData = await enrollmentResponse.json();

        if (enrollmentData.success) {
            // Store district enrollment data for tooltips
            if (!currentMapData.map_data) {
                currentMapData.map_data = {};
            }
            currentMapData.map_data.districts = enrollmentData.districts || [];

            // Display in right panel
            handleStateClick(stateName);
        }
    } catch (error) {
        console.error('Error loading district data:', error);
    }
}

/**
 * Render districts within the zoomed state
 */
async function renderDistrictsInState(districts, stateName) {
    if (!districts || districts.length === 0) {
        console.warn('No districts found for', stateName);
        return;
    }

    // Find the state group element
    const stateGroup = d3.select(`.state-group[data-state="${stateName}"]`);
    if (stateGroup.empty()) {
        console.error('State group not found for', stateName);
        return;
    }

    // Create a new group for districts inside the state group
    const districtGroup = stateGroup.append('g')
        .attr('class', 'district-group')
        .attr('data-state', stateName);

    // Bind district data
    const districtElements = districtGroup.selectAll('.district')
        .data(districts)
        .enter()
        .append('g')
        .attr('class', 'district')
        .attr('data-district', d => d.properties.NAME_2 || d.properties.name);

    // Add district paths
    districtElements.append('path')
        .attr('class', 'district-path')
        .attr('d', path)
        .attr('fill', 'rgba(96, 165, 250, 0.3)')
        .attr('stroke', 'rgba(255, 255, 255, 0.6)')
        .attr('stroke-width', 0.5)
        .style('opacity', 0)
        .on('mouseenter', handleDistrictHover)
        .on('mouseleave', handleDistrictUnhover)
        .on('click', handleDistrictClick);

    // Add district labels
    districtElements.append('text')
        .attr('class', 'district-label')
        .attr('transform', d => {
            const centroid = path.centroid(d);
            return `translate(${centroid[0]}, ${centroid[1]})`;
        })
        .attr('text-anchor', 'middle')
        .attr('fill', '#fff')
        .attr('font-size', '5px')  // Increased from 4px for better readability
        .attr('font-weight', '500')
        .attr('pointer-events', 'none')
        .style('opacity', 0)
        .text(d => {
            const name = d.properties.NAME_2 || d.properties.name || '';
            return name.length > 12 ? name.substring(0, 10) + '...' : name;
        });

    // Optimized district entrance animation
    gsap.from('.district-path', {
        duration: 0.5,  // Reduced from 0.8s
        scale: 0.8,
        opacity: 0,
        stagger: 0.005,  // Reduced stagger
        ease: 'power2.out',  // Simpler easing
        transformOrigin: 'center center',
        delay: 0.8,  // Reduced delay
        force3D: true,  // Hardware acceleration
        onComplete: () => {
            gsap.to('.district-path', {
                duration: 0.2,
                opacity: 0.6,
                ease: 'power2.out'
            });
        }
    });

    gsap.from('.district-label', {
        duration: 0.4,  // Reduced from 0.6s
        opacity: 0,
        scale: 0.8,
        stagger: 0.005,
        delay: 1.0,  // Reduced delay
        ease: 'power2.out',
        transformOrigin: 'center center',
        onComplete: () => {
            gsap.to('.district-label', {
                duration: 0.2,
                opacity: 0.9,
                ease: 'power2.out'
            });
        }
    });
}

/**
 * Handle district hover
 */
function handleDistrictHover(event, d) {
    const districtPath = d3.select(event.currentTarget);

    gsap.to(districtPath.node(), {
        duration: 0.2,
        attr: {
            'stroke-width': 1,
            stroke: '#ff6600'
        },
        fill: 'rgba(255, 102, 0, 0.5)',
        ease: 'power2.out'
    });

    showDistrictTooltip(event, d);
}

/**
 * Handle district unhover
 */
function handleDistrictUnhover(event, d) {
    const districtPath = d3.select(event.currentTarget);

    gsap.to(districtPath.node(), {
        duration: 0.2,
        attr: {
            'stroke-width': 0.5,
            stroke: 'rgba(255, 255, 255, 0.6)'
        },
        fill: 'rgba(96, 165, 250, 0.3)',
        ease: 'power2.out'
    });

    hideDistrictTooltip();
}

/**
 * Handle district click
 */
function handleDistrictClick(event, d) {
    const districtName = d.properties.NAME_2 || d.properties.name;
    console.log('District clicked:', districtName);

    // You can add district-specific functionality here
    // For now, just show in console
}

/**
 * Show district tooltip with enrollment data
 */
function showDistrictTooltip(event, d) {
    let tooltip = document.getElementById('mapTooltip');

    if (!tooltip) {
        tooltip = document.createElement('div');
        tooltip.id = 'mapTooltip';
        tooltip.className = 'map-tooltip-3d';
        document.body.appendChild(tooltip);
    }

    const districtName = d.properties.NAME_2 || d.properties.name;
    const stateName = d.properties.NAME_1 || d.properties.state;

    // Get enrollment data for this district from current map data
    let districtEnrollment = 0;
    if (currentMapData && currentMapData.map_data && currentMapData.map_data.districts) {
        const districtData = currentMapData.map_data.districts.find(dist =>
            dist.district && dist.district.toLowerCase() === districtName.toLowerCase()
        );
        if (districtData) {
            districtEnrollment = districtData.total_enrollment || 0;
        }
    }

    tooltip.innerHTML = `
        <div class="tooltip-header">
            <i class="fas fa-map-pin"></i> ${districtName}
        </div>
        <div class="tooltip-content">
            <div class="tooltip-row">
                <span><i class="fas fa-map"></i> State:</span>
                <strong>${stateName}</strong>
            </div>
            ${districtEnrollment > 0 ? `
            <div class="tooltip-row">
                <span><i class="fas fa-users"></i> Enrollment:</span>
                <strong>${formatNumber(districtEnrollment)}</strong>
            </div>
            ` : ''}
        </div>
    `;

    tooltip.style.left = `${event.pageX + 15}px`;
    tooltip.style.top = `${event.pageY + 15}px`;

    gsap.from(tooltip, {
        duration: 0.2,
        opacity: 0,
        y: -5,
        ease: 'power2.out'
    });

    tooltip.style.display = 'block';
}

/**
 * Hide district tooltip
 */
function hideDistrictTooltip() {
    const tooltip = document.getElementById('mapTooltip');
    if (tooltip) {
        tooltip.style.display = 'none';
        tooltip.style.opacity = '0';
    }
}

/**
 * Show back button with GSAP animation
 */
function showBackButton() {
    let backBtn = document.getElementById('mapBackButton');

    if (!backBtn) {
        backBtn = document.createElement('button');
        backBtn.id = 'mapBackButton';
        backBtn.className = 'map-back-button';
        backBtn.innerHTML = '<i class="fas fa-arrow-left"></i> Back to India';
        backBtn.onclick = resetToIndiaView;
        document.querySelector('.map-display').appendChild(backBtn);
    }

    gsap.from(backBtn, {
        duration: 0.4,
        x: -20,
        opacity: 0,
        ease: 'back.out(1.7)'
    });

    backBtn.style.display = 'flex';
}

/**
 * Reset to India view with GSAP animation
 */
function resetToIndiaView() {
    currentView = 'india';
    selectedState = null;

    // Create GSAP timeline for smooth reset
    const tl = gsap.timeline();

    // Remove district layers
    tl.to('.district-group', {
        duration: 0.4,
        opacity: 0,
        ease: 'power2.in',
        onComplete: () => {
            d3.selectAll('.district-group').remove();
        }
    });

    // Reset all states
    tl.to('.state-group', {
        duration: 0.6,
        opacity: 1,
        scale: 1,
        ease: 'power2.inOut'
    }, '-=0.2');

    tl.to('.state-path', {
        duration: 0.6,
        attr: {
            stroke: 'rgba(255, 255, 255, 0.4)',
            'stroke-width': 1.5
        },
        filter: 'drop-shadow(0 4px 8px rgba(0,0,0,0.3))',
        ease: 'power2.inOut'
    }, '-=0.6');

    // Hide back button
    const backBtn = document.getElementById('mapBackButton');
    if (backBtn) {
        gsap.to(backBtn, {
            duration: 0.3,
            x: -20,
            opacity: 0,
            ease: 'power2.in',
            onComplete: () => {
                backBtn.style.display = 'none';
            }
        });
    }
}

/**
 * Show state tooltip with enrollment data
 */
function showStateTooltip(event, d) {
    let tooltip = document.getElementById('mapTooltip');

    if (!tooltip) {
        tooltip = document.createElement('div');
        tooltip.id = 'mapTooltip';
        tooltip.className = 'map-tooltip-3d';
        document.body.appendChild(tooltip);
    }

    const stateName = d.properties.NAME_1 || d.properties.name;
    const enrollment = getEnrollmentForState(stateName);

    tooltip.innerHTML = `
        <div class="tooltip-header">
            <i class="fas fa-map-marker-alt"></i> ${stateName}
        </div>
        <div class="tooltip-content">
            <div class="tooltip-row">
                <span><i class="fas fa-users"></i> Total Enrollment:</span>
                <strong>${formatNumber(enrollment)}</strong>
            </div>
            <div class="tooltip-hint">
                <i class="fas fa-hand-pointer"></i> Click to view districts
            </div>
        </div>
    `;

    tooltip.style.left = `${event.pageX + 15}px`;
    tooltip.style.top = `${event.pageY + 15}px`;

    gsap.from(tooltip, {
        duration: 0.2,
        opacity: 0,
        y: -5,
        ease: 'power2.out'
    });

    tooltip.style.display = 'block';
}

/**
 * Hide state tooltip
 */
function hideStateTooltip() {
    const tooltip = document.getElementById('mapTooltip');
    if (tooltip) {
        tooltip.style.display = 'none';
        tooltip.style.opacity = '0';
    }
}

/**
 * Programmatically expand a state on the map
 * Called from search results to auto-expand queried state
 */
/**
 * Pan and Zoom to specific state to fill screen
 */
async function panAndZoomToState(stateName, trendData = null) {
    if (!geoData || !geoData.features) {
        console.warn('GeoData not loaded');
        return;
    }

    // specific handling for normalized names
    const stateFeature = geoData.features.find(f => {
        const name = f.properties.NAME_1 || f.properties.name;
        // Simple normalization
        return name && name.toLowerCase().replace(/[^a-z]/g, '') === stateName.toLowerCase().replace(/[^a-z]/g, '');
    });

    if (!stateFeature) {
        console.warn(`State not found for zoom: ${stateName}`);
        return;
    }

    // Mark as state view
    currentView = 'state';
    selectedState = stateFeature.properties.NAME_1 || stateFeature.properties.name;

    // Calculate bounds
    const bounds = path.bounds(stateFeature);
    const dx = bounds[1][0] - bounds[0][0];
    const dy = bounds[1][1] - bounds[0][1];
    const x = (bounds[0][0] + bounds[1][0]) / 2;
    const y = (bounds[0][1] + bounds[1][1]) / 2;

    // Get container dimensions
    const container = document.getElementById('indiaMapChart');
    const width = container.clientWidth;
    const height = container.clientHeight;

    // Calculate scale with padding
    const scale = Math.max(1, Math.min(8, 0.85 / Math.max(dx / width, dy / height)));
    const translate = [width / 2 - scale * x, height / 2 - scale * y];

    // GSAP Animation Timeline
    const tl = gsap.timeline();

    // 1. Fade out everything else
    tl.to('.state-group', {
        duration: 0.5,
        opacity: 0.1,
        ease: 'power2.out'
    });

    // 2. Highlight selected state
    const stateGroup = d3.select(`.state-group[data-state="${selectedState}"]`);

    // Starburst Effect
    if (typeof createStarburst === 'function') createStarburst(stateGroup, x, y);

    tl.to(stateGroup.node(), {
        duration: 0.8,
        opacity: 1,
        filter: 'drop-shadow(0 0 15px #ffaa00)',
        ease: 'power3.out'
    }, '<');

    // 3. Zoom via transform
    // We animate the map group 'g'
    tl.to('.map-group', {
        duration: 1.2,
        transform: `translate(${translate[0]}px, ${translate[1]}px) scale(${scale})`,
        transformOrigin: '0 0',
        ease: 'power2.inOut',
        onComplete: () => {
            // Show info box if data provided
            if (trendData) {
                showTrendInfoBox(selectedState, trendData);
            }
        }
    }, '<');

    // 4. Load districts (optional)
    // await loadDistrictData(selectedState);
}

// Make globally available
window.panAndZoomToState = panAndZoomToState;

/**
 * Creates user-requested "Starburst" light ray effect
 */
function createStarburst(stateGroup, x, y) {
    // Clean up old effects
    d3.selectAll('.starburst-layer').remove();

    // Create layer BEHIND the map paths but inside main group
    // We append to the parent of stateGroup (g.map-group) but use insert to put it behind
    const burstLayer = d3.select('.map-group')
        .insert('g', ':first-child')
        .attr('class', 'starburst-layer')
        .attr('transform', `translate(${x}, ${y})`);

    // 1. Ray Beams
    const rayCount = 12;
    for (let i = 0; i < rayCount; i++) {
        const angle = (360 / rayCount) * i;
        burstLayer.append('path')
            .attr('d', 'M0,0 L0,-1600') // Long ray
            .attr('class', 'burst-ray')
            .style('stroke', 'url(#burstGradient)')
            .style('stroke-width', 20 + Math.random() * 30) // Thicker energetic rays
            .style('fill', 'none')
            .style('opacity', 0)
            .attr('transform', `rotate(${angle})`);
    }

    // GSAP Animation for rays (Explosion)
    gsap.to('.burst-ray', {
        duration: 2.2,
        opacity: 0.6,
        rotation: "+=25",
        scale: 1.4,
        ease: "power2.out",
        stagger: { from: "random", amount: 0.4 }
    });

    // 2. Core Glow Ring (Shockwave)
    burstLayer.append('circle')
        .attr('r', 10)
        .style('fill', 'none')
        .style('stroke', '#ffaa00')
        .style('stroke-width', 5)
        .style('opacity', 1)
        .transition()
        .duration(1500)
        .attr('r', 500)
        .style('opacity', 0)
        .style('stroke-width', 0)
        .ease(d3.easeExpOut);

    // Define Gradient
    const svg = d3.select('#india-map-svg');
    let defs = svg.select('defs');
    if (defs.empty()) defs = svg.append('defs');

    if (defs.select('#burstGradient').empty()) {
        const gradient = defs.append('linearGradient')
            .attr('id', 'burstGradient')
            .attr('gradientUnits', 'userSpaceOnUse')
            .attr('x1', 0).attr('y1', 0)
            .attr('x2', 0).attr('y2', -800);

        gradient.append('stop').attr('offset', '0%').attr('stop-color', '#fff7cc').attr('stop-opacity', 0.9); // Bright center
        gradient.append('stop').attr('offset', '30%').attr('stop-color', '#ffaa00').attr('stop-opacity', 0.6); // Orange mid
        gradient.append('stop').attr('offset', '100%').attr('stop-color', '#ff4400').attr('stop-opacity', 0);  // Fade out
    }
}

function showTrendInfoBox(stateName, trendData) {
    if (typeof showTrendDashboardV2 === 'function') {
        showTrendDashboardV2(stateName, trendData);
    } else if (typeof showTrendDashboard === 'function') {
        showTrendDashboard(stateName, trendData);
    } else {
        console.warn('Dashboard not available, using fallback');
        // Simple fallback
        alert(`Trend in ${stateName}: ${trendData.description}`);
    }

    // Trigger District Dots if we have a feature
    // We need to find the feature again or pass it. 
    // Ideally panAndZoomToState should call renderDistrictDots, but we can do it here if we find the feature
    if (geoData && geoData.features) {
        const stateFeature = geoData.features.find(f => {
            const name = f.properties.NAME_1 || f.properties.name;
            return name && name.toLowerCase().replace(/[^a-z]/g, '') === stateName.toLowerCase().replace(/[^a-z]/g, '');
        });
        if (stateFeature) {
            renderDistrictDots(stateFeature, trendData);
        }
    }
}

/**
 * Render glowing dots for districts
 */
function renderDistrictDots(stateFeature, trendData) {
    if (!stateFeature) return;

    d3.selectAll('.district-dot-group').remove();

    const bounds = path.bounds(stateFeature);
    const [[x0, y0], [x1, y1]] = bounds;

    // Robust bounds check
    if (!isFinite(x0) || !isFinite(x1)) return;

    const p0 = projection.invert([x0, y0]);
    const p1 = projection.invert([x1, y1]);

    const lonMin = Math.min(p0[0], p1[0]);
    const lonMax = Math.max(p0[0], p1[0]);
    const latMin = Math.min(p0[1], p1[1]);
    const latMax = Math.max(p0[1], p1[1]);

    const points = [];
    const numDistricts = 35;
    let attempts = 0;

    // Create density
    while (points.length < numDistricts && attempts < 800) {
        const lon = lonMin + Math.random() * (lonMax - lonMin);
        const lat = latMin + Math.random() * (latMax - latMin);

        if (d3.geoContains(stateFeature, [lon, lat])) {
            const isAnomaly = (points.length === 5); // 6th point is anomaly
            points.push({
                coordinates: [lon, lat],
                value: Math.random(),
                isAnomaly: isAnomaly,
                name: isAnomaly && trendData?.visualization?.data?.district ?
                    trendData.visualization.data.district : `District ${points.length}`
            });
        }
        attempts++;
    }

    // Render
    const dotGroup = d3.select('.map-group')
        .append('g')
        .attr('class', 'district-dot-group');

    const dots = dotGroup.selectAll('.district-dot')
        .data(points)
        .enter()
        .append('g')
        .attr('class', 'district-dot')
        .attr('transform', d => {
            const [x, y] = projection(d.coordinates);
            return `translate(${x}, ${y})`;
        });

    // Dot Circle
    dots.append('circle')
        .attr('r', 0)
        .attr('fill', d => d.isAnomaly ? '#ff5555' : '#00eaff')
        .attr('filter', 'drop-shadow(0 0 2px rgba(0,255,255,0.5))')
        .transition()
        .duration(800)
        .delay((d, i) => i * 40)
        .attr('r', d => d.isAnomaly ? 1.2 : 0.6) // Relative size
        .ease(d3.easeBcakhOut || d3.easeCubicOut);

    // Anomaly Pulse
    const anomalyDots = dots.filter(d => d.isAnomaly);

    anomalyDots.append('circle')
        .attr('r', 1.2)
        .attr('fill', 'none')
        .attr('stroke', '#ff5555')
        .attr('stroke-width', 0.2)
        .classed('pulsing-ring', true);

    gsap.to('.pulsing-ring', {
        attr: { r: 5, opacity: 0 },
        strokeWidth: 0,
        duration: 1.5,
        repeat: -1,
        ease: "power1.out"
    });
}

