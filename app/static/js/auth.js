/**
 * Authentication helper
 */

// Mock authentication - in production, use proper JWT or session management
const mockUser = {
    id: 1,
    username: 'admin',
    email: 'admin@company.com',
    role: 'admin'
};

function getCurrentUser() {
    // In production, fetch from server
    return mockUser;
}

function isAuthenticated() {
    return getCurrentUser() != null;
}

function redirect ToLogin() {
    if (!isAuthenticated()) {
        window.location.href = '/login';
    }
}

// Check authentication on page load
document.addEventListener('DOMContentLoaded', () => {
    redirectToLogin();
});
