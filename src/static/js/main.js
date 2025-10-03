// Main JavaScript file for Movie Recommendation System

// Global variables
let currentUser = null;
let authToken = null;

// API Base URL
const API_BASE_URL = '';

// Initialize authentication status
function checkAuthStatus() {
    const token = localStorage.getItem('authToken');
    const userData = localStorage.getItem('userData');

    console.log('Checking auth status - token:', !!token, 'userData:', !!userData);

    if (token && userData) {
        try {
            authToken = token;
            currentUser = JSON.parse(userData);
            updateNavigation(true);
        } catch (e) {
            console.error('Error parsing user data:', e);
            // Clear invalid data
            localStorage.removeItem('authToken');
            localStorage.removeItem('userData');
            authToken = null;
            currentUser = null;
            updateNavigation(false);
        }
    } else {
        authToken = null;
        currentUser = null;
        updateNavigation(false);
    }
}

// Update navigation based on authentication status
function updateNavigation(isAuthenticated) {
    const signupNav = document.getElementById('signup-nav');
    const loginNav = document.getElementById('login-nav');
    const userNav = document.getElementById('user-nav');
    const usernameDisplay = document.getElementById('username-display');
    const getRecommendationsBtn = document.getElementById('get-recommendations-btn');
    const recommendationText = document.getElementById('recommendation-text');

    console.log('Updating navigation, isAuthenticated:', isAuthenticated, 'currentUser:', currentUser);

    if (isAuthenticated && currentUser) {
        // Show user navigation, hide auth links
        if (signupNav) signupNav.style.display = 'none';
        if (loginNav) loginNav.style.display = 'none';
        if (userNav) userNav.style.display = 'block';
        if (usernameDisplay) usernameDisplay.textContent = currentUser.username;
        if (getRecommendationsBtn) getRecommendationsBtn.style.display = 'inline-block';
        if (recommendationText) recommendationText.style.display = 'block';
    } else {
        // Show guest navigation, hide user menu
        if (signupNav) signupNav.style.display = 'block';
        if (loginNav) loginNav.style.display = 'block';
        if (userNav) userNav.style.display = 'none';
        if (getRecommendationsBtn) getRecommendationsBtn.style.display = 'none';
        if (recommendationText) recommendationText.style.display = 'none';
    }
}

// Logout function
function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('userData');
    authToken = null;
    currentUser = null;
    updateNavigation(false);
    showAlert('You have been logged out successfully', 'success');

    // Redirect to home page
    if (window.location.pathname !== '/') {
        window.location.href = '/';
    }
}

// Show alert messages
function showAlert(message, type = 'info', duration = 5000) {
    const alertContainer = document.getElementById('alert-container');
    if (!alertContainer) return;

    const alertId = 'alert-' + Date.now();
    const alertHtml = `
        <div class="alert alert-${type} alert-dismissible fade show" id="${alertId}" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;

    alertContainer.insertAdjacentHTML('beforeend', alertHtml);

    // Auto-dismiss after duration
    if (duration > 0) {
        setTimeout(() => {
            const alertElement = document.getElementById(alertId);
            if (alertElement) {
                const bsAlert = new bootstrap.Alert(alertElement);
                bsAlert.close();
            }
        }, duration);
    }
}

// Make authenticated API requests
async function makeAuthenticatedRequest(url, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    if (authToken) {
        headers['Authorization'] = `Bearer ${authToken}`;
    }

    const response = await fetch(url, {
        ...options,
        headers
    });

    if (response.status === 401) {
        // Token expired or invalid
        logout();
        throw new Error('Authentication required');
    }

    return response;
}

// Format date
function formatDate(dateString) {
    if (!dateString) return 'Unknown';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Format rating display
function formatRating(rating) {
    if (!rating) return 'Not rated';
    return parseFloat(rating).toFixed(1);
}

// Generate star rating HTML
function generateStarRating(rating, interactive = false, movieId = null) {
    const fullStars = Math.floor(rating);
    const hasHalfStar = rating % 1 >= 0.5;
    const emptyStars = 5 - fullStars - (hasHalfStar ? 1 : 0);

    let starsHtml = '';

    // Full stars
    for (let i = 0; i < fullStars; i++) {
        starsHtml += `<i class="fas fa-star text-warning"></i>`;
    }

    // Half star
    if (hasHalfStar) {
        starsHtml += `<i class="fas fa-star-half-alt text-warning"></i>`;
    }

    // Empty stars
    for (let i = 0; i < emptyStars; i++) {
        starsHtml += `<i class="far fa-star text-warning"></i>`;
    }

    if (interactive && movieId) {
        return `<div class="interactive-rating" data-movie-id="${movieId}">${starsHtml}</div>`;
    }

    return starsHtml;
}

// Get poster URL with fallback
function getPosterUrl(posterPath) {
    if (!posterPath) {
        return '/static/images/no-poster.svg';
    }

    // If it's already a full URL, return as is
    if (posterPath.startsWith('http')) {
        return posterPath;
    }

    // TMDB poster URL
    return `https://image.tmdb.org/t/p/w500${posterPath}`;
}

// Truncate text
function truncateText(text, maxLength = 150) {
    if (!text) return '';
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}

// Debounce function for search
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Show loading spinner
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.style.display = 'block';
    }
}

// Hide loading spinner
function hideLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.style.display = 'none';
    }
}

// Initialize tooltips
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Initialize the application
document.addEventListener('DOMContentLoaded', function () {
    checkAuthStatus();
    initializeTooltips();
});

// Handle authentication errors globally
window.addEventListener('unhandledrejection', function (event) {
    if (event.reason && event.reason.message === 'Authentication required') {
        showAlert('Please log in to continue', 'warning');
        event.preventDefault();
    }
});

// Export functions for use in other scripts
window.MovieRecApp = {
    checkAuthStatus,
    updateNavigation,
    logout,
    showAlert,
    makeAuthenticatedRequest,
    formatDate,
    formatRating,
    generateStarRating,
    getPosterUrl,
    truncateText,
    debounce,
    showLoading,
    hideLoading,
    currentUser: () => currentUser,
    authToken: () => authToken
};
