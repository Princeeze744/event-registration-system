// Charts.js - Custom chart functionality for the event registration system

class EventCharts {
    constructor() {
        this.charts = {};
    }
    
    initTrendChart(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');
        this.charts.trend = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.map(item => item.date),
                datasets: [{
                    label: 'Registrations per Day',
                    data: data.map(item => item.registrations),
                    borderColor: 'rgb(99, 102, 241)',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    tension: 0.3,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'top',
                    },
                    title: {
                        display: true,
                        text: 'Registration Trends'
                    }
                }
            }
        });
    }
    
    initTicketChart(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');
        this.charts.ticket = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: Object.keys(data),
                datasets: [{
                    data: Object.values(data),
                    backgroundColor: [
                        'rgb(99, 102, 241)', // Indigo
                        'rgb(139, 92, 246)', // Purple
                        'rgb(236, 72, 153)'  // Pink
                    ],
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'top',
                    },
                    title: {
                        display: true,
                        text: 'Ticket Distribution'
                    }
                }
            }
        });
    }
    
    initRevenueChart(canvasId, data) {
        // This could be implemented for revenue tracking
        console.log('Revenue chart initialization would go here');
    }
    
    updateChart(chartName, newData) {
        if (this.charts[chartName]) {
            this.charts[chartName].data = newData;
            this.charts[chartName].update();
        }
    }
}

// Initialize charts when the page loads
document.addEventListener('DOMContentLoaded', function() {
    // Check if we're on a page that needs charts
    if (document.getElementById('trendChart') || document.getElementById('ticketChart')) {
        window.eventCharts = new EventCharts();
        
        // If data is available in global variables, initialize charts
        if (typeof trendData !== 'undefined') {
            window.eventCharts.initTrendChart('trendChart', trendData);
        }
        
        if (typeof ticketData !== 'undefined') {
            window.eventCharts.initTicketChart('ticketChart', ticketData);
        }
    }
});

// Function to export data
function exportData(format) {
    fetch('/api/registrants')
        .then(response => response.json())
        .then(data => {
            if (format === 'csv') {
                exportToCSV(data, 'event_registrations.csv');
            } else if (format === 'json') {
                exportToJSON(data, 'event_registrations.json');
            }
        })
        .catch(error => {
            console.error('Error exporting data:', error);
            showNotification('Error exporting data', 'error');
        });
}

// Export to CSV
function exportToCSV(data, filename) {
    const headers = ['ID', 'First Name', 'Last Name', 'Email', 'Ticket Type', 'Quantity', 'Total Cost', 'Paid', 'Registration Date'];
    const csvData = data.map(row => [
        row.id,
        row.first_name,
        row.last_name,
        row.email,
        row.ticket_type,
        row.quantity,
        row.total_cost,
        row.paid ? 'Yes' : 'No',
        row.registration_date
    ]);
    
    let csvContent = headers.join(',') + '\n';
    csvData.forEach(row => {
        csvContent += row.map(field => `"${field}"`).join(',') + '\n';
    });
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    link.style.visibility = 'hidden';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showNotification('Data exported to CSV', 'success');
}

// Export to JSON
function exportToJSON(data, filename) {
    const jsonContent = JSON.stringify(data, null, 2);
    const blob = new Blob([jsonContent], { type: 'application/json;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    link.style.visibility = 'hidden';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showNotification('Data exported to JSON', 'success');
}

// Show notification
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 z-50 px-4 py-3 rounded-lg shadow-lg border-l-4 ${
        type === 'success' ? 'bg-green-100 border-green-500 text-green-700' :
        type === 'error' ? 'bg-red-100 border-red-500 text-red-700' :
        'bg-blue-100 border-blue-500 text-blue-700'
    }`;
    notification.innerHTML = `
        <div class="flex items-center">
            <i class="fas ${
                type === 'success' ? 'fa-check-circle' :
                type === 'error' ? 'fa-exclamation-circle' :
                'fa-info-circle'
            } mr-2"></i>
            <span>${message}</span>
        </div>
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.classList.add('opacity-0', 'transition-opacity', 'duration-300');
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}