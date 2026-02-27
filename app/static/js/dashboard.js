/**
 * Dashboard JavaScript - Chart and data handling
 */

const API_BASE = '/api';
let charts = {};

/**
 * Show loading indicator
 */
function showLoading(show = true) {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.style.display = show ? 'flex' : 'none';
    }
}

/**
 * Fetch and display summary metrics
 */
async function loadSummaryMetrics() {
    try {
        const response = await fetch(`${API_BASE}/summary`);
        if (!response.ok) throw new Error('Failed to load summary');
        
        const data = await response.json();
        
        // Update card values
        document.getElementById('totalClaims').textContent = data.total_claims || '0';
        document.getElementById('approvedClaims').textContent = data.claims_approved || '0';
        document.getElementById('pendingClaims').textContent = data.claims_pending || '0';
        document.getElementById('totalAmount').textContent = `$${(data.submitted_amount || 0).toLocaleString()}`;
        document.getElementById('approvalRate').textContent = `${(data.approval_rate || 0).toFixed(1)}%`;
        document.getElementById('avgProcessing').textContent = `${(data.avg_processing_days || 0).toFixed(1)} days`;
        
    } catch (error) {
        console.error('Error loading summary metrics:', error);
    }
}

/**
 * Load and render claims by type chart
 */
async function loadClaimsByTypeChart() {
    try {
        const response = await fetch(`${API_BASE}/claims-by-type`);
        if (!response.ok) throw new Error('Failed to load data');
        
        const result = await response.json();
        const data = result.data || [];
        
        const ctx = document.getElementById('claimsByTypeChart').getContext('2d');
        
        if (charts.claimsByType) charts.claimsByType.destroy();
        
        charts.claimsByType = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: data.map(d => d.type),
                datasets: [{
                    data: data.map(d => d.count),
                    backgroundColor: [
                        '#667eea', '#764ba2', '#48bb78', '#ed8936',
                        '#f56565', '#4299e1', '#38b2ac', '#d69e2e'
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: { legend: { position: 'right' } }
            }
        });
    } catch (error) {
        console.error('Error loading claims by type:', error);
    }
}

/**
 * Load and render claims by status chart
 */
async function loadClaimsByStatusChart() {
    try {
        const response = await fetch(`${API_BASE}/claims-by-status`);
        if (!response.ok) throw new Error('Failed to load data');
        
        const result = await response.json();
        const data = result.data || [];
        
        const ctx = document.getElementById('claimsByStatusChart').getContext('2d');
        
        if (charts.claimsByStatus) charts.claimsByStatus.destroy();
        
        charts.claimsByStatus = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.map(d => d.status),
                datasets: [{
                    data: data.map(d => d.count),
                    backgroundColor: ['#48bb78', '#ed8936', '#f56565', '#4299e1']
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: { legend: { position: 'bottom' } }
            }
        });
    } catch (error) {
        console.error('Error loading claims by status:', error);
    }
}

/**
 * Load and render daily trends chart
 */
async function loadDailyTrendsChart() {
    try {
        const response = await fetch(`${API_BASE}/daily-metrics?days=30`);
        if (!response.ok) throw new Error('Failed to load data');
        
        const result = await response.json();
        const data = result.data || [];
        
        const ctx = document.getElementById('dailyTrendsChart').getContext('2d');
        
        if (charts.dailyTrends) charts.dailyTrends.destroy();
        
        charts.dailyTrends = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.map(d => d.date),
                datasets: [
                    {
                        label: 'Claims Count',
                        data: data.map(d => d.claims_count),
                        borderColor: '#667eea',
                        backgroundColor: 'rgba(102, 126, 234, 0.1)',
                        tension: 0.4,
                        yAxisID: 'y'
                    },
                    {
                        label: 'Approved Amount ($)',
                        data: data.map(d => d.approved_amount),
                        borderColor: '#48bb78',
                        backgroundColor: 'rgba(72, 187, 120, 0.05)',
                        tension: 0.4,
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                interaction: { mode: 'index', intersect: false },
                scales: {
                    y: { type: 'linear', display: true, position: 'left' },
                    y1: { type: 'linear', display: true, position: 'right' }
                }
            }
        });
    } catch (error) {
        console.error('Error loading daily trends:', error);
    }
}

/**
 * Load and render processing time distribution
 */
async function loadProcessingTimeChart() {
    try {
        const response = await fetch(`${API_BASE}/processing-time-distribution`);
        if (!response.ok) throw new Error('Failed to load data');
        
        const result = await response.json();
        const data = result.data || [];
        
        const ctx = document.getElementById('processingTimeChart').getContext('2d');
        
        if (charts.processingTime) charts.processingTime.destroy();
        
        charts.processingTime = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.map(d => d.bucket),
                datasets: [{
                    label: 'Number of Claims',
                    data: data.map(d => d.count),
                    backgroundColor: '#764ba2'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                indexAxis: 'y'
            }
        });
    } catch (error) {
        console.error('Error loading processing time:', error);
    }
}

/**
 * Load and render top claim types
 */
async function loadTopClaimTypesChart() {
    try {
        const response = await fetch(`${API_BASE}/top-claim-types?limit=10`);
        if (!response.ok) throw new Error('Failed to load data');
        
        const result = await response.json();
        const data = result.data || [];
        
        const ctx = document.getElementById('topClaimTypesChart').getContext('2d');
        
        if (charts.topTypes) charts.topTypes.destroy();
        
        charts.topTypes = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.map(d => d.claim_type),
                datasets: [
                    {
                        label: 'Claims Count',
                        data: data.map(d => d.count),
                        backgroundColor: '#667eea'
                    },
                    {
                        label: 'Approval Rate %',
                        data: data.map(d => d.approval_rate),
                        backgroundColor: '#48bb78',
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                indexAxis: 'x',
                scales: {
                    y: { type: 'linear', display: true, position: 'left' },
                    y1: { type: 'linear', display: true, position: 'right', max: 100 }
                }
            }
        });
    } catch (error) {
        console.error('Error loading top claim types:', error);
    }
}

/**
 * Load awaiting action claims
 */
async function loadAwaitingAction() {
    try {
        const response = await fetch(`${API_BASE}/claims-awaiting-action?limit=10`);
        if (!response.ok) throw new Error('Failed to load data');
        
        const result = await response.json();
        const data = result.data || [];
        
        const container = document.getElementById('awaitingActionList');
        container.innerHTML = data.map(claim => `
            <div class="claim-item">
                <div>
                    <div class="claim-item-id">${claim.claim_id}</div>
                    <small>${claim.claim_type}</small>
                </div>
                <div>
                    <div class="claim-item-amount">$${claim.claim_amount.toLocaleString()}</div>
                    <span class="claim-item-status">${claim.status}</span>
                </div>
            </div>
        `).join('') || '<p>No claims awaiting action</p>';
        
    } catch (error) {
        console.error('Error loading awaiting action:', error);
    }
}

/**
 * Load high-value claims
 */
async function loadHighValueClaims() {
    try {
        const response = await fetch(`${API_BASE}/high-value-claims?threshold=10000&limit=10`);
        if (!response.ok) throw new Error('Failed to load data');
        
        const result = await response.json();
        const data = result.data || [];
        
        const container = document.getElementById('highValueList');
        container.innerHTML = data.map(claim => `
            <div class="claim-item">
                <div>
                    <div class="claim-item-id">${claim.claim_id}</div>
                    <small>${claim.customer_id}</small>
                </div>
                <div>
                    <div class="claim-item-amount">$${claim.claim_amount.toLocaleString()}</div>
                    <span class="claim-item-status">${claim.priority}</span>
                </div>
            </div>
        `).join('') || '<p>No high-value claims</p>';
        
    } catch (error) {
        console.error('Error loading high-value claims:', error);
    }
}

/**
 * Initialize dashboard
 */
async function initializeDashboard() {
    showLoading(true);
    
    try {
        await Promise.all([
            loadSummaryMetrics(),
            loadClaimsByTypeChart(),
            loadClaimsByStatusChart(),
            loadDailyTrendsChart(),
            loadProcessingTimeChart(),
            loadTopClaimTypesChart(),
            loadAwaitingAction(),
            loadHighValueClaims()
        ]);
    } finally {
        showLoading(false);
    }
}

// Auto-refresh dashboard every 5 minutes
setInterval(() => {
    initializeDashboard();
}, 5 * 60 * 1000);

// Initialize on page load
document.addEventListener('DOMContentLoaded', initializeDashboard);
