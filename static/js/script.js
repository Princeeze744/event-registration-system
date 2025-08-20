// Event Registration System JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Real-time updates for admin dashboard
    if (document.getElementById('admin-dashboard')) {
        setInterval(updateDashboardStats, 30000); // Update every 30 seconds
    }
    
    // Form validation
    const forms = document.querySelectorAll('.needs-validation');
    Array.prototype.slice.call(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
    
    // Calculate ticket total in real-time
    const ticketType = document.getElementById('ticket_type');
    const quantity = document.getElementById('quantity');
    const totalCost = document.getElementById('total-cost');
    
    if (ticketType && quantity && totalCost) {
        const prices = {
            'general': 50,
            'vip': 100
        };
        
        function calculateTotal() {
            const type = ticketType.value;
            const qty = parseInt(quantity.value) || 1;
            const total = prices[type] * qty;
            totalCost.textContent = `$${total.toFixed(2)}`;
        }
        
        ticketType.addEventListener('change', calculateTotal);
        quantity.addEventListener('input', calculateTotal);
        
        // Initial calculation
        calculateTotal();
    }
});

// Update dashboard stats
function updateDashboardStats() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            // Update the stats cards
            document.querySelector('[data-stat="total"]').textContent = data.total_registrations;
            document.querySelector('[data-stat="paid"]').textContent = data.paid_registrations;
            document.querySelector('[data-stat="unpaid"]').textContent = data.unpaid_registrations;
            document.querySelector('[data-stat="vip"]').textContent = data.vip_registrations;
            document.querySelector('[data-stat="revenue"]').textContent = `$${data.total_revenue.toFixed(2)}`;
            document.querySelector('[data-stat="projected"]').textContent = `$${data.projected_revenue.toFixed(2)}`;
            
            // Show update notification
            showNotification('Dashboard updated', 'success');
        })
        .catch(error => {
            console.error('Error updating dashboard:', error);
        });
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

// Export data function
function exportData(format) {
    fetch('/api/registrants')
        .then(response => response.json())
        .then(data => {
            if (format === 'csv') {
                exportToCSV(data, 'registrations.csv');
            } else if (format === 'json') {
                exportToJSON(data, 'registrations.json');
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