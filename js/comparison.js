/* ========================================
   COMPARISON FUNCTIONALITY
   ======================================== */

let comparisonCharts = {};

function selectComparisonType(type, element) {
    // Update active state
    document.querySelectorAll('.type-card').forEach(card => {
        card.classList.remove('active');
    });
    element.classList.add('active');
    
    // Hide all comparison configs
    document.querySelectorAll('.comparison-config').forEach(config => {
        config.style.display = 'none';
    });
    
    // Show selected config
    const configMap = {
        'stations': 'stationComparison',
        'periods': 'periodComparison',
        'seasons': 'seasonComparison',
        'years': 'yearComparison'
    };
    
    const configId = configMap[type];
    if (configId) {
        const config = document.getElementById(configId);
        if (config) config.style.display = 'block';
    }
    
    // Hide results
    document.getElementById('comparisonResults').style.display = 'none';
}

async function compareStations() {
    const selectedStations = Array.from(
        document.querySelectorAll('input[name="compare-station"]:checked')
    ).map(cb => cb.value);
    
    if (selectedStations.length < 2 || selectedStations.length > 5) {
        showNotification('Please select 2-5 stations to compare', 'warning');
        return;
    }
    
    const startDate = document.getElementById('stationStartDate').value;
    const endDate = document.getElementById('stationEndDate').value;
    const interval = document.getElementById('stationInterval').value;
    
    if (!startDate || !endDate) {
        showNotification('Please select date range', 'warning');
        return;
    }
    
    showLoading('Comparing stations...');
    
    try {
        const response = await fetch('/api/comparison/stations', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                stations: selectedStations,
                start_date: startDate,
                end_date: endDate,
                interval: interval
            })
        });
        
        if (!response.ok) throw new Error('Comparison failed');
        
        const data = await response.json();
        
        displayComparisonResults(data, 'stations');
        
        hideLoading();
        showNotification('Comparison completed successfully', 'success');
        
    } catch (error) {
        hideLoading();
        showNotification('Comparison failed: ' + error.message, 'error');
    }
}

async function comparePeriods() {
    const period1Station = document.getElementById('period1Station').value;
    const period1Start = document.getElementById('period1Start').value;
    const period1End = document.getElementById('period1End').value;
    
    const period2Station = document.getElementById('period2Station').value;
    const period2Start = document.getElementById('period2Start').value;
    const period2End = document.getElementById('period2End').value;
    
    if (!period1Start || !period1End || !period2Start || !period2End) {
        showNotification('Please select date ranges for both periods', 'warning');
        return;
    }
    
    showLoading('Comparing periods...');
    
    try {
        const response = await fetch('/api/comparison/periods', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                station: period1Station,
                period1_start: period1Start,
                period1_end: period1End,
                period2_start: period2Start,
                period2_end: period2End,
                interval: 'daily'
            })
        });
        
        if (!response.ok) throw new Error('Comparison failed');
        
        const data = await response.json();
        
        displayPeriodComparison(data);
        
        hideLoading();
        showNotification('Period comparison completed', 'success');
        
    } catch (error) {
        hideLoading();
        showNotification('Comparison failed: ' + error.message, 'error');
    }
}

function displayComparisonResults(data, type) {
    const resultsSection = document.getElementById('comparisonResults');
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
    
    // Display stats
    const statsGrid = document.getElementById('comparisonStatsGrid');
    statsGrid.innerHTML = Object.keys(data).map(station => {
        const stats = data[station].stats;
        return `
            <div class="comparison-stat-card">
                <h4>${station}</h4>
                <div class="value">${stats.temperature.mean.toFixed(1)}°C</div>
                <div class="change">Avg Temperature</div>
            </div>
        `;
    }).join('');
    
    // Create comparison charts
    // You can customize these based on your needs
    showNotification('Comparison results displayed', 'info');
}

function displayPeriodComparison(data) {
    const resultsSection = document.getElementById('comparisonResults');
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
    
    // Display comparison statistics and charts
    showNotification('Period comparison displayed', 'info');
}

// Initialize dates to current month
document.addEventListener('DOMContentLoaded', function() {
    const today = new Date();
    const firstDay = new Date(today.getFullYear(), today.getMonth(), 1);
    const lastDay 