/* ========================================
   DASHBOARD FUNCTIONALITY
   ======================================== */

let dashboardCharts = {
    temperature: null,
    humidity: null,
    rainfall: null,
    pressure: null
};

// Load dashboard data
async function loadDashboardData() {
    const selectedStations = Array.from(
        document.querySelectorAll('input[name="dashboard-station"]:checked')
    ).map(cb => cb.value);
    
    if (selectedStations.length === 0) {
        showNotification('Please select at least one station', 'warning');
        return;
    }
    
    const days = parseInt(document.getElementById('dashboardPeriod').value);
    
    showLoading('Loading dashboard data...');
    
    try {
        const response = await fetch('/api/dashboard/overview', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                stations: selectedStations,
                days: days
            })
        });
        
        if (!response.ok) throw new Error('Failed to load data');
        
        const data = await response.json();
        
        // Update quick stats
        updateQuickStats(data.statistics, data.total_records);
        
        // Update charts
        updateDashboardCharts(data.chart_data);
        
        hideLoading();
        showNotification('Dashboard updated successfully', 'success');
        
    } catch (error) {
        hideLoading();
        showNotification('Error loading dashboard: ' + error.message, 'error');
    }
}

function updateQuickStats(stats, totalRecords) {
    document.getElementById('recordsToday').textContent = formatNumber(totalRecords);
    document.getElementById('avgTemp').textContent = stats.temperature.mean.toFixed(1) + '°C';
    document.getElementById('totalRainfall').textContent = stats.rainfall.total.toFixed(1) + ' mm';
}

function updateDashboardCharts(chartData) {
    // Temperature Chart
    if (dashboardCharts.temperature) {
        dashboardCharts.temperature.destroy();
    }
    
    dashboardCharts.temperature = new Chart(
        document.getElementById('temperatureChart'),
        {
            type: 'line',
            data: {
                labels: chartData.labels,
                datasets: chartData.datasets.temperature
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top' },
                    title: {
                        display: true,
                        text: 'Temperature Trends (°C)'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: false,
                        title: { display: true, text: 'Temperature (°C)' }
                    }
                }
            }
        }
    );
    
    // Humidity Chart
    if (dashboardCharts.humidity) {
        dashboardCharts.humidity.destroy();
    }
    
    dashboardCharts.humidity = new Chart(
        document.getElementById('humidityChart'),
        {
            type: 'line',
            data: {
                labels: chartData.labels,
                datasets: chartData.datasets.humidity
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top' },
                    title: {
                        display: true,
                        text: 'Humidity Trends (%)'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        title: { display: true, text: 'Humidity (%)' }
                    }
                }
            }
        }
    );
    
    // Rainfall Chart
    if (dashboardCharts.rainfall) {
        dashboardCharts.rainfall.destroy();
    }
    
    dashboardCharts.rainfall = new Chart(
        document.getElementById('rainfallChart'),
        {
            type: 'bar',
            data: {
                labels: chartData.labels,
                datasets: chartData.datasets.rainfall
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top' },
                    title: {
                        display: true,
                        text: 'Rainfall Distribution (mm)'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: { display: true, text: 'Rainfall (mm)' }
                    }
                }
            }
        }
    );
    
    // Pressure Chart
    if (dashboardCharts.pressure) {
        dashboardCharts.pressure.destroy();
    }
    
    dashboardCharts.pressure = new Chart(
        document.getElementById('pressureChart'),
        {
            type: 'line',
            data: {
                labels: chartData.labels,
                datasets: chartData.datasets.pressure
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top' },
                    title: {
                        display: true,
                        text: 'Pressure Trends (hPa)'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: false,
                        title: { display: true, text: 'Pressure (hPa)' }
                    }
                }
            }
        }
    );
}

// Load download history
async function loadDownloadHistory() {
    try {
        const response = await fetch('/api/history/downloads?limit=10');
        const history = await response.json();
        
        const tbody = document.getElementById('downloadHistoryBody');
        
        if (history.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center">No download history</td></tr>';
            return;
        }
        
        tbody.innerHTML = history.map(item => `
            <tr>
                <td>${item.filename}</td>
                <td><span class="badge">${item.file_type.toUpperCase()}</span></td>
                <td>${formatNumber(item.record_count || 0)}</td>
                <td>${formatFileSize(item.file_size || 0)}</td>
                <td>${formatDateTime(item.created_at)}</td>
                <td>
                    ${item.uploaded_to_drive ? 
                        '<i class="fas fa-cloud-upload-alt text-success"></i> Uploaded' : 
                        '<i class="fas fa-desktop text-info"></i> Local'}
                </td>
            </tr>
        `).join('');
        
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Auto-load on page load
document.addEventListener('DOMContentLoaded', function() {
    if (document.getElementById('temperatureChart')) {
        loadDashboardData();
        loadDownloadHistory();
    }
});