// Authentication JavaScript for Movie Recommendation System

// Initialize signup form
function initializeSignupForm() {
    const signupForm = document.getElementById('signup-form');
    const togglePassword = document.getElementById('toggle-password');
    const passwordInput = document.getElementById('password');
    const confirmPasswordInput = document.getElementById('confirm-password');

    // Toggle password visibility
    if (togglePassword && passwordInput) {
        togglePassword.addEventListener('click', function () {
            const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordInput.setAttribute('type', type);

            const icon = this.querySelector('i');
            icon.classList.toggle('fa-eye');
            icon.classList.toggle('fa-eye-slash');
        });
    }

    // Handle form submission
    if (signupForm) {
        signupForm.addEventListener('submit', handleSignup);
    }

    // Real-time password confirmation validation
    if (confirmPasswordInput && passwordInput) {
        confirmPasswordInput.addEventListener('input', function () {
            if (this.value !== passwordInput.value) {
                this.setCustomValidity('Passwords do not match');
                this.classList.add('is-invalid');
            } else {
                this.setCustomValidity('');
                this.classList.remove('is-invalid');
                this.classList.add('is-valid');
            }
        });
    }
}

// Initialize login form
function initializeLoginForm() {
    const loginForm = document.getElementById('login-form');
    const togglePassword = document.getElementById('toggle-password');
    const passwordInput = document.getElementById('password');

    // Toggle password visibility
    if (togglePassword && passwordInput) {
        togglePassword.addEventListener('click', function () {
            const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordInput.setAttribute('type', type);

            const icon = this.querySelector('i');
            icon.classList.toggle('fa-eye');
            icon.classList.toggle('fa-eye-slash');
        });
    }

    // Handle form submission
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
}

// Handle signup form submission
async function handleSignup(event) {
    event.preventDefault();

    const form = event.target;
    const formData = new FormData(form);
    const submitBtn = document.getElementById('signup-btn');

    // Get form values
    const userData = {
        username: formData.get('username'),
        email: formData.get('email'),
        password: formData.get('password'),
        confirm_password: formData.get('confirm-password')
    };

    // Client-side validation
    const validationResult = validateSignupForm(userData);
    if (!validationResult.isValid) {
        MovieRecApp.showAlert(validationResult.message, 'danger');
        return;
    }

    // Disable submit button
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Creating Account...';

    try {
        const response = await fetch('/auth/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(userData)
        });

        const result = await response.json();

        if (response.ok) {
            MovieRecApp.showAlert('Account created successfully! Please log in.', 'success');

            // Redirect to login page after a short delay
            setTimeout(() => {
                window.location.href = '/login';
            }, 2000);
        } else {
            MovieRecApp.showAlert(result.detail || 'Registration failed', 'danger');
        }
    } catch (error) {
        console.error('Signup error:', error);
        MovieRecApp.showAlert('Network error. Please try again.', 'danger');
    } finally {
        // Re-enable submit button
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="fas fa-user-plus me-2"></i>Create Account';
    }
}

// Handle login form submission
async function handleLogin(event) {
    event.preventDefault();

    const form = event.target;
    const formData = new FormData(form);
    const submitBtn = document.getElementById('login-btn');

    // Get form values
    const loginData = {
        username: formData.get('username'),
        password: formData.get('password')
    };

    // Disable submit button
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Signing In...';

    try {
        const response = await fetch('/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(loginData)
        });

        const result = await response.json();

        if (response.ok) {
            // Store authentication data
            localStorage.setItem('authToken', result.access_token);

            // Get user information
            const userResponse = await fetch('/auth/me', {
                headers: {
                    'Authorization': `Bearer ${result.access_token}`
                }
            });

            if (userResponse.ok) {
                const userData = await userResponse.json();
                localStorage.setItem('userData', JSON.stringify(userData));

                MovieRecApp.showAlert('Login successful! Welcome back.', 'success');

                // Redirect to home page after a short delay
                setTimeout(() => {
                    window.location.href = '/';
                }, 1500);
            } else {
                throw new Error('Failed to get user information');
            }
        } else {
            MovieRecApp.showAlert(result.detail || 'Login failed', 'danger');
        }
    } catch (error) {
        console.error('Login error:', error);
        MovieRecApp.showAlert('Login failed. Please check your credentials.', 'danger');
    } finally {
        // Re-enable submit button
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="fas fa-sign-in-alt me-2"></i>Sign In';
    }
}

// Validate email format
function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Validate password strength
function validatePassword(password) {
    const minLength = 6;
    const hasUpperCase = /[A-Z]/.test(password);
    const hasLowerCase = /[a-z]/.test(password);
    const hasNumbers = /\d/.test(password);

    return {
        isValid: password.length >= minLength,
        length: password.length >= minLength,
        hasUpperCase,
        hasLowerCase,
        hasNumbers,
        score: [
            password.length >= minLength,
            hasUpperCase,
            hasLowerCase,
            hasNumbers
        ].filter(Boolean).length
    };
}

// Show password strength indicator
function showPasswordStrength(password, targetElement) {
    const validation = validatePassword(password);
    const strengthTexts = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'];
    const strengthColors = ['danger', 'danger', 'warning', 'info', 'success'];

    const strengthText = strengthTexts[validation.score] || 'Very Weak';
    const strengthColor = strengthColors[validation.score] || 'danger';

    if (targetElement) {
        targetElement.innerHTML = `
            <div class="password-strength">
                <div class="progress" style="height: 5px;">
                    <div class="progress-bar bg-${strengthColor}" 
                         style="width: ${(validation.score / 4) * 100}%"></div>
                </div>
                <small class="text-${strengthColor}">Password strength: ${strengthText}</small>
            </div>
        `;
    }
}

// Check if user is already logged in and redirect
function checkAuthAndRedirect() {
    const token = localStorage.getItem('authToken');
    const userData = localStorage.getItem('userData');

    // Only redirect if we have both valid token and user data
    if (token && userData) {
        try {
            JSON.parse(userData); // Test if userData is valid JSON
            console.log('User already logged in, redirecting to home');
            window.location.href = '/';
        } catch (e) {
            // Invalid user data, clear it
            localStorage.removeItem('authToken');
            localStorage.removeItem('userData');
        }
    }
}

// Comprehensive form validation
function validateSignupForm(userData) {
    // Username validation
    if (!userData.username || userData.username.length < 6 || userData.username.length > 16) {
        return { isValid: false, message: 'Username must be 6-16 characters long' };
    }

    if (!/^[a-zA-Z0-9_]+$/.test(userData.username)) {
        return { isValid: false, message: 'Username can only contain letters, numbers, and underscores' };
    }

    // Email validation
    if (!userData.email || !validateEmail(userData.email)) {
        return { isValid: false, message: 'Please enter a valid email address' };
    }

    // Password validation
    const passwordValidation = validatePasswordStrength(userData.password);
    if (!passwordValidation.isValid) {
        return { isValid: false, message: getPasswordErrorMessage(passwordValidation) };
    }

    // Password confirmation
    if (userData.password !== userData.confirm_password) {
        return { isValid: false, message: 'Passwords do not match' };
    }

    return { isValid: true, message: 'Valid' };
}

function getPasswordErrorMessage(validation) {
    if (!validation.length) return 'Password must be at least 8 characters long';
    if (!validation.hasUpperCase) return 'Password must contain at least one uppercase letter';
    if (!validation.hasLowerCase) return 'Password must contain at least one lowercase letter';
    if (!validation.hasNumbers) return 'Password must contain at least one number';
    if (!validation.hasSpecialChar) return 'Password must contain at least one special character (!@#$%^&*(),.?":{}|<>)';
    return 'Password does not meet requirements';
}

// Enhanced password validation
function validatePasswordStrength(password) {
    const minLength = 8;
    const hasUpperCase = /[A-Z]/.test(password);
    const hasLowerCase = /[a-z]/.test(password);
    const hasNumbers = /\d/.test(password);
    const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(password);

    return {
        isValid: password && password.length >= minLength && hasUpperCase && hasLowerCase && hasNumbers && hasSpecialChar,
        length: password && password.length >= minLength,
        hasUpperCase,
        hasLowerCase,
        hasNumbers,
        hasSpecialChar,
        score: [
            password && password.length >= minLength,
            hasUpperCase,
            hasLowerCase,
            hasNumbers,
            hasSpecialChar
        ].filter(Boolean).length
    };
}

// Initialize auth pages
document.addEventListener('DOMContentLoaded', function () {
    console.log('Auth page loaded, pathname:', window.location.pathname);

    // Check if user is already logged in on auth pages
    if (window.location.pathname === '/login' || window.location.pathname === '/signup') {
        console.log('On auth page, checking if already logged in');
        checkAuthAndRedirect();
    }

    // Add real-time password validation
    const passwordInput = document.getElementById('password');
    if (passwordInput) {
        console.log('Password input found, adding validation');
        passwordInput.addEventListener('input', function () {
            const validation = validatePasswordStrength(this.value);
            updatePasswordStrengthDisplay(validation);
        });
    }
});

// Update password strength display
function updatePasswordStrengthDisplay(validation) {
    const strengthContainer = document.getElementById('password-strength');
    if (!strengthContainer) return;

    const strengthTexts = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'];
    const strengthColors = ['danger', 'danger', 'warning', 'info', 'success'];

    const strengthText = strengthTexts[validation.score] || 'Very Weak';
    const strengthColor = strengthColors[validation.score] || 'danger';

    strengthContainer.innerHTML = `
        <div class="password-strength mt-2">
            <div class="progress" style="height: 5px;">
                <div class="progress-bar bg-${strengthColor}"
                     style="width: ${(validation.score / 5) * 100}%"></div>
            </div>
            <small class="text-${strengthColor}">Password strength: ${strengthText}</small>
            <div class="password-requirements mt-1">
                <small class="d-block ${validation.length ? 'text-success' : 'text-muted'}">
                    <i class="fas ${validation.length ? 'fa-check' : 'fa-times'} me-1"></i>
                    At least 8 characters
                </small>
                <small class="d-block ${validation.hasUpperCase ? 'text-success' : 'text-muted'}">
                    <i class="fas ${validation.hasUpperCase ? 'fa-check' : 'fa-times'} me-1"></i>
                    One uppercase letter
                </small>
                <small class="d-block ${validation.hasLowerCase ? 'text-success' : 'text-muted'}">
                    <i class="fas ${validation.hasLowerCase ? 'fa-check' : 'fa-times'} me-1"></i>
                    One lowercase letter
                </small>
                <small class="d-block ${validation.hasNumbers ? 'text-success' : 'text-muted'}">
                    <i class="fas ${validation.hasNumbers ? 'fa-check' : 'fa-times'} me-1"></i>
                    One number
                </small>
                <small class="d-block ${validation.hasSpecialChar ? 'text-success' : 'text-muted'}">
                    <i class="fas ${validation.hasSpecialChar ? 'fa-check' : 'fa-times'} me-1"></i>
                    One special character
                </small>
            </div>
        </div>
    `;
}
