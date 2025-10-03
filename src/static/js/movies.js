// Movies JavaScript for Movie Recommendation System

// Global variables for movies
let currentMovies = [];
let currentPage = 1;
let totalPages = 1;
let currentQuery = '';
let currentMovieForRating = null;

// Load popular movies on page load
async function loadPopularMovies(page = 1) {
    try {
        MovieRecApp.showLoading('loading-spinner');

        const url = `/movies/popular?page=${page}`;
        const response = await MovieRecApp.makeAuthenticatedRequest(url);

        if (response.ok) {
            const data = await response.json();
            currentMovies = data.movies;
            currentPage = data.current_page;
            totalPages = data.total_pages;

            displayMovies(currentMovies);
            updatePagination();
            updateMoviesTitle('Movies');
            updateActiveButton('');
        } else {
            throw new Error('Failed to load popular movies');
        }
    } catch (error) {
        console.error('Error loading popular movies:', error);
        MovieRecApp.showAlert('Failed to load popular movies', 'danger');
    } finally {
        MovieRecApp.hideLoading('loading-spinner');
    }
}

// Search movies
async function searchMovies(query, page = 1) {
    if (!query.trim()) return;

    try {
        MovieRecApp.showLoading('loading-spinner');

        const url = `/movies/search?query=${encodeURIComponent(query)}&page=${page}`;
        const response = await MovieRecApp.makeAuthenticatedRequest(url);

        if (response.ok) {
            const data = await response.json();
            currentMovies = data.movies;
            currentPage = data.current_page;
            totalPages = data.total_pages;
            currentQuery = query;

            displayMovies(currentMovies);
            updatePagination();
            updateMoviesTitle(`Search Results for "${query}"`);
            updateActiveButton('search-results-btn');

            // Show search results button
            document.getElementById('search-results-btn').style.display = 'inline-block';
        } else {
            throw new Error('Search failed');
        }
    } catch (error) {
        console.error('Error searching movies:', error);
        MovieRecApp.showAlert('Search failed. Please try again.', 'danger');
    } finally {
        MovieRecApp.hideLoading('loading-spinner');
    }
}

// Get user recommendations
async function getUserRecommendations() {
    if (!MovieRecApp.currentUser()) {
        MovieRecApp.showAlert('Please log in to get recommendations', 'warning');
        return;
    }

    try {
        MovieRecApp.showLoading('loading-spinner');

        const response = await MovieRecApp.makeAuthenticatedRequest('/movies/recommendations/user?limit=10');

        if (response.ok) {
            const data = await response.json();
            currentMovies = data.movies;
            currentPage = 1;
            totalPages = 1;

            displayMovies(currentMovies);
            updatePagination();
            updateMoviesTitle('Your Personalized Recommendations');
            updateActiveButton('recommendations-btn');

            // Show recommendations button
            document.getElementById('recommendations-btn').style.display = 'inline-block';

            if (currentMovies.length === 0) {
                MovieRecApp.showAlert('No recommendations available yet. Rate some movies to get personalized recommendations!', 'info');
            }
        } else {
            throw new Error('Failed to get recommendations');
        }
    } catch (error) {
        console.error('Error getting recommendations:', error);
        MovieRecApp.showAlert('Failed to get recommendations. Please try again.', 'danger');
    } finally {
        MovieRecApp.hideLoading('loading-spinner');
    }
}

// Display movies in grid
function displayMovies(movies) {
    const moviesGrid = document.getElementById('movies-grid');
    if (!moviesGrid) return;

    if (movies.length === 0) {
        moviesGrid.innerHTML = `
            <div class="col-12 text-center py-5">
                <i class="fas fa-film fa-3x text-muted mb-3"></i>
                <h4 class="text-muted">No movies found</h4>
                <p class="text-muted">Try searching for something else or check back later.</p>
            </div>
        `;
        return;
    }

    moviesGrid.innerHTML = movies.map(movie => createMovieCard(movie)).join('');

    // Add event listeners for rating buttons
    document.querySelectorAll('.rate-movie-btn').forEach(btn => {
        btn.addEventListener('click', function () {
            const movieId = this.dataset.movieId;
            const movie = movies.find(m => m.id == movieId);
            if (movie) {
                openRatingModal(movie);
            }
        });
    });
}

// Create movie card HTML
function createMovieCard(movie) {
    const posterUrl = MovieRecApp.getPosterUrl(movie.poster_path);
    const releaseYear = movie.release_date ? new Date(movie.release_date).getFullYear() : 'Unknown';
    const averageRating = movie.average_rating ? parseFloat(movie.average_rating).toFixed(1) : 'N/A';
    const userRating = movie.user_rating ? parseFloat(movie.user_rating).toFixed(1) : null;

    return `
        <div class="col-lg-3 col-md-4 col-sm-6 mb-4">
            <div class="card movie-card h-100 shadow-sm">
                <div class="movie-poster-container">
                    <img src="${posterUrl}" class="card-img-top movie-poster" alt="${movie.title}">
                    <div class="movie-overlay">
                        <div class="movie-actions">
                            ${MovieRecApp.currentUser() ? `
                                <button class="btn btn-primary btn-sm rate-movie-btn" data-movie-id="${movie.id}">
                                    <i class="fas fa-star me-1"></i>Rate
                                </button>
                            ` : ''}
                        </div>
                    </div>
                </div>
                <div class="card-body d-flex flex-column">
                    <h6 class="card-title movie-title">${movie.title}</h6>
                    <p class="card-text text-muted small mb-2">${releaseYear}</p>
                    <p class="card-text movie-overview">${MovieRecApp.truncateText(movie.overview, 100)}</p>
                    <div class="mt-auto">
                        <div class="d-flex justify-content-between align-items-center">
                            <div class="movie-rating">
                                <small class="text-muted">
                                    <i class="fas fa-star text-warning me-1"></i>${averageRating}
                                </small>
                            </div>
                            ${userRating ? `
                                <div class="user-rating">
                                    <small class="text-success">
                                        <i class="fas fa-user me-1"></i>${userRating}
                                    </small>
                                </div>
                            ` : ''}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// Open rating modal
function openRatingModal(movie) {
    currentMovieForRating = movie;

    const modal = document.getElementById('ratingModal');
    const posterImg = document.getElementById('rating-movie-poster');
    const titleElement = document.getElementById('rating-movie-title');
    const starRating = document.getElementById('star-rating');

    posterImg.src = MovieRecApp.getPosterUrl(movie.poster_path);
    titleElement.textContent = movie.title;

    // Reset star rating
    resetStarRating();

    // Set current user rating if exists
    if (movie.user_rating) {
        setStarRating(movie.user_rating);
    }

    const bsModal = new bootstrap.Modal(modal);
    bsModal.show();
}

// Initialize star rating interaction
function initializeStarRating() {
    const stars = document.querySelectorAll('#star-rating i');
    let selectedRating = 0;

    stars.forEach((star, index) => {
        star.addEventListener('mouseenter', function () {
            highlightStars(index + 1);
        });

        star.addEventListener('mouseleave', function () {
            highlightStars(selectedRating);
        });

        star.addEventListener('click', function () {
            selectedRating = index + 1;
            setStarRating(selectedRating);
        });
    });

    // Submit rating button
    document.getElementById('submit-rating-btn').addEventListener('click', function () {
        if (selectedRating > 0 && currentMovieForRating) {
            submitRating(currentMovieForRating.id, selectedRating);
        } else {
            MovieRecApp.showAlert('Please select a rating', 'warning');
        }
    });
}

// Highlight stars
function highlightStars(rating) {
    const stars = document.querySelectorAll('#star-rating i');
    stars.forEach((star, index) => {
        if (index < rating) {
            star.classList.remove('far');
            star.classList.add('fas');
            star.classList.add('text-warning');
        } else {
            star.classList.remove('fas');
            star.classList.add('far');
            star.classList.remove('text-warning');
        }
    });
}

// Set star rating
function setStarRating(rating) {
    highlightStars(rating);
    // Store the rating for submission
    document.getElementById('star-rating').dataset.rating = rating;
}

// Reset star rating
function resetStarRating() {
    const stars = document.querySelectorAll('#star-rating i');
    stars.forEach(star => {
        star.classList.remove('fas');
        star.classList.add('far');
        star.classList.remove('text-warning');
    });
    document.getElementById('star-rating').dataset.rating = '0';
}

// Submit movie rating
async function submitRating(movieId, rating) {
    try {
        const response = await MovieRecApp.makeAuthenticatedRequest('/movies/rate', {
            method: 'POST',
            body: JSON.stringify({
                movie_id: movieId,
                rating: rating
            })
        });

        if (response.ok) {
            MovieRecApp.showAlert('Rating submitted successfully!', 'success');

            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('ratingModal'));
            modal.hide();

            // Update the movie in current movies list
            const movieIndex = currentMovies.findIndex(m => m.id === movieId);
            if (movieIndex !== -1) {
                currentMovies[movieIndex].user_rating = rating;
                displayMovies(currentMovies);
            }
        } else {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to submit rating');
        }
    } catch (error) {
        console.error('Error submitting rating:', error);
        MovieRecApp.showAlert('Failed to submit rating. Please try again.', 'danger');
    }
}

// Update pagination
function updatePagination() {
    const pagination = document.getElementById('pagination');
    if (!pagination || totalPages <= 1) {
        pagination.innerHTML = '';
        return;
    }

    let paginationHtml = '';

    // Previous button
    if (currentPage > 1) {
        paginationHtml += `
            <li class="page-item">
                <a class="page-link" href="#" data-page="${currentPage - 1}">Previous</a>
            </li>
        `;
    }

    // Page numbers
    const startPage = Math.max(1, currentPage - 2);
    const endPage = Math.min(totalPages, currentPage + 2);

    for (let i = startPage; i <= endPage; i++) {
        paginationHtml += `
            <li class="page-item ${i === currentPage ? 'active' : ''}">
                <a class="page-link" href="#" data-page="${i}">${i}</a>
            </li>
        `;
    }

    // Next button
    if (currentPage < totalPages) {
        paginationHtml += `
            <li class="page-item">
                <a class="page-link" href="#" data-page="${currentPage + 1}">Next</a>
            </li>
        `;
    }

    pagination.innerHTML = paginationHtml;

    // Add click events
    pagination.querySelectorAll('a[data-page]').forEach(link => {
        link.addEventListener('click', function (e) {
            e.preventDefault();
            const page = parseInt(this.dataset.page);
            handlePageChange(page);
        });
    });
}

// Handle page change
function handlePageChange(page) {
    if (currentQuery) {
        searchMovies(currentQuery, page);
    } else {
        loadPopularMovies(page);
    }
}

// Update movies title
function updateMoviesTitle(title) {
    const titleElement = document.getElementById('movies-title');
    if (titleElement) {
        titleElement.textContent = title;
    }
}

// Update active button
function updateActiveButton(activeButtonId) {
    document.querySelectorAll('.btn-group .btn').forEach(btn => {
        btn.classList.remove('active');
    });

    const activeButton = document.getElementById(activeButtonId);
    if (activeButton) {
        activeButton.classList.add('active');
    }
}

// Initialize movies page
function initializeMoviesPage() {
    // Search form
    const searchForm = document.getElementById('search-form');
    if (searchForm) {
        searchForm.addEventListener('submit', function (e) {
            e.preventDefault();
            const query = document.getElementById('search-query').value.trim();
            if (query) {
                searchMovies(query);
            }
        });
    }

    // Button event listeners removed for popular button

    const searchResultsBtn = document.getElementById('search-results-btn');
    if (searchResultsBtn) {
        searchResultsBtn.addEventListener('click', () => {
            if (currentQuery) {
                searchMovies(currentQuery);
            }
        });
    }

    const recommendationsBtn = document.getElementById('recommendations-btn');
    if (recommendationsBtn) {
        recommendationsBtn.addEventListener('click', getUserRecommendations);
    }

    const getRecommendationsBtn = document.getElementById('get-recommendations-btn');
    if (getRecommendationsBtn) {
        getRecommendationsBtn.addEventListener('click', getUserRecommendations);
    }

    // Initialize star rating
    initializeStarRating();
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function () {
    initializeMoviesPage();
});
