/* ========================================
   MAIN JAVASCRIPT - BMD Advanced System
   ======================================== */

// Global utilities
function showLoading(message = 'Loading...') {
    const overlay = document.getElementById('loadingOverlay');
    const messageEl = overlay.querySelector('p');
    if (messageEl) messageEl.textContent = message;
    overlay.classList.add('active');
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    overlay.classList.remove('active');
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-exclamation-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };
    
    notification.innerHTML = `
        <i class="fas ${icons[type]}"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideInRight 0.3s ease-out reverse';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 4000);
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
    }
}

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
    }
}

// Theme toggle
function toggleTheme() {
    const body = document.body;
    const themeIcon = document.getElementById('themeIcon');
    
    if (body.classList.contains('dark-theme')) {
        body.classList.remove('dark-theme');
        themeIcon.classList.remove('fa-sun');
        themeIcon.classList.add('fa-moon');
        localStorage.setItem('theme', 'light');
    } else {
        body.classList.add('dark-theme');
        themeIcon.classList.remove('fa-moon');
        themeIcon.classList.add('fa-sun');
        localStorage.setItem('theme', 'dark');
    }
}

// Date formatting
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// File size formatting
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Number formatting
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Scheduler status
async function showSchedulerStatus() {
    try {
        const response = await fetch('/api/scheduler/status');
        const data = await response.json();
        
        const modalBody = document.getElementById('schedulerModalBody');
        modalBody.innerHTML = `
            <div class="scheduler-status">
                <div class="status-item">
                    <h4><i class="fas fa-circle ${data.running ? 'text-success' : 'text-danger'}"></i> 
                        Scheduler Status</h4>
                    <p>${data.running ? 'Running' : 'Stopped'}</p>
                </div>
                
                <h4 style="margin-top: 25px; margin-bottom: 15px;">Scheduled Jobs:</h4>
                ${data.jobs.map(job => `
                    <div class="job-item">
                        <h5>${job.name}</h5>
                        <p><strong>Next Run:</strong> ${job.next_run ? formatDateTime(job.next_run) : 'N/A'}</p>
                    </div>
                `).join('')}
                
                <div style="margin-top: 25px; padding: 20px; background: var(--light-color); border-radius: 8px;">
                    <h4><i class="fas fa-info-circle"></i> Auto-Download Settings</h4>
                    <p><strong>Schedule:</strong> Every Sunday at 10:00 AM</p>
                    <p><strong>Action:</strong> Download all stations data from last 7 days</p>
                    <p><strong>Google Drive:</strong> Auto-upload enabled</p>
                </div>
            </div>
        `;
        
        openModal('schedulerModal');
    } catch (error) {
        showNotification('Failed to load scheduler status', 'error');
    }
}

// Update current date
function updateCurrentDate() {
    const dateEl = document.getElementById('currentDate');
    if (dateEl) {
        const now = new Date();
        dateEl.textContent = now.toLocaleDateString('en-US', {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('BMD Advanced Weather System - Initialized');
    
    // Update date
    updateCurrentDate();
    setInterval(updateCurrentDate, 60000); // Update every minute
    
    // Load saved theme
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        document.body.classList.add('dark-theme');
        const themeIcon = document.getElementById('themeIcon');
        if (themeIcon) {
            themeIcon.classList.remove('fa-moon');
            themeIcon.classList.add('fa-sun');
        }
    }
    
    // Show welcome notification
    setTimeout(() => {
        showNotification('Welcome to BMD Advanced Weather System', 'success');
    }, 500);
});

// Export functions for use in other scripts
window.BMDUtils = {
    showLoading,
    hideLoading,
    showNotification,
    formatDate,
    formatDateTime,
    formatFileSize,
    formatNumber,
    closeModal,
    openModal
};