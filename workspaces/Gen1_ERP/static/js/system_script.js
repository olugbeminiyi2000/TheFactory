// system_script.js
// Core JavaScript functionalities for the System Module
// Handles dynamic UI updates, form validations, and interactivity for Users, Teams, and Permissions

document.addEventListener('DOMContentLoaded', function () {
    // Initialize modules only when DOM is fully loaded
    initializeSystemModule();
});

function initializeSystemModule() {
    setupUserFormValidation();
    setupTeamFormValidation();
    setupPermissionFormValidation();
    bindDynamicEvents();
}

// User Form Validation
function setupUserFormValidation() {
    const userForm = document.getElementById('user-form');
    if (!userForm) return;

    userForm.addEventListener('submit', function (e) {
        const email = document.getElementById('email').value;
        const password = document.getElementById('password_hash').value;
        const role = document.getElementById('role').value;

        let isValid = true;
        clearErrors();

        if (!validateEmail(email)) {
            showError('email-error', 'Please enter a valid email address.');
            isValid = false;
        }

        if (password.length < 6) {
            showError('password-error', 'Password must be at least 6 characters long.');
            isValid = false;
        }

        if (!role.trim()) {
            showError('role-error', 'Role is required.');
            isValid = false;
        }

        if (!isValid) {
            e.preventDefault();
        }
    });
}

// Team Form Validation
function setupTeamFormValidation() {
    const teamForm = document.getElementById('team-form');
    if (!teamForm) return;

    teamForm.addEventListener('submit', function (e) {
        const name = document.getElementById('name').value;

        let isValid = true;
        clearErrors();

        if (!name.trim()) {
            showError('name-error', 'Team name is required.');
            isValid = false;
        }

        if (!isValid) {
            e.preventDefault();
        }
    });
}

// Permission Form Validation
function setupPermissionFormValidation() {
    const permissionForm = document.getElementById('permission-form');
    if (!permissionForm) return;

    permissionForm.addEventListener('submit', function (e) {
        const name = document.getElementById('name').value;
        const resource = document.getElementById('resource').value;
        const action = document.getElementById('action').value;

        let isValid = true;
        clearErrors();

        if (!name.trim()) {
            showError('name-error', 'Permission name is required.');
            isValid = false;
        }

        if (!resource.trim()) {
            showError('resource-error', 'Resource is required.');
            isValid = false;
        }

        if (!action.trim()) {
            showError('action-error', 'Action is required.');
            isValid = false;
        }

        if (!isValid) {
            e.preventDefault();
        }
    });
}

// Utility Functions
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(String(email).toLowerCase());
}

function showError(elementId, message) {
    const errorElement = document.getElementById(elementId);
    if (errorElement) {
        errorElement.textContent = message;
        errorElement.style.display = 'block';
    }
}

function clearErrors() {
    const errors = document.querySelectorAll('.error-message');
    errors.forEach(el => {
        el.textContent = '';
        el.style.display = 'none';
    });
}

// Dynamic Event Binding (for elements added after DOM load)
function bindDynamicEvents() {
    // Example: Bind delete confirmation to dynamically added buttons
    document.addEventListener('click', function(e) {
        if (e.target && e.target.classList.contains('delete-btn')) {
            if (!confirm('Are you sure you want to delete this item?')) {
                e.preventDefault();
            }
        }
    });
}