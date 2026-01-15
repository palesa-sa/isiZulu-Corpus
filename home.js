// home.js

// Logout functionality
document.addEventListener('DOMContentLoaded', function() {
    const logoutBtn = document.getElementById('logoutLink');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', function(e) {
            e.preventDefault(); // Prevent default link behavior
            alert('You have been logged out!');
            window.location.href = 'index.html'; // Redirect to login page
        });
    }
});
