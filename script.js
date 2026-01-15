// Show/Hide forms
function showSignup() {
  document.getElementById("loginBox").classList.add("hidden");
  document.getElementById("signupBox").classList.remove("hidden");
  document.getElementById("forgotBox").classList.add("hidden");
}

function showLogin() {
  document.getElementById("loginBox").classList.remove("hidden");
  document.getElementById("signupBox").classList.add("hidden");
  document.getElementById("forgotBox").classList.add("hidden");
}

function showForgot() {
  document.getElementById("loginBox").classList.add("hidden");
  document.getElementById("signupBox").classList.add("hidden");
  document.getElementById("forgotBox").classList.remove("hidden");
}

// Signup function
function signup() {
  let name = document.getElementById("signupName").value.trim();
  let email = document.getElementById("signupEmail").value.trim();
  let password = document.getElementById("signupPassword").value.trim();

  if (!name || !email || !password) {
    alert("Please fill in all fields.");
    return;
  }

  // Check if user already exists
  let users = JSON.parse(localStorage.getItem("users")) || [];
  let exists = users.find(u => u.email === email);

  if (exists) {
    alert("Account with this email already exists.");
    return;
  }

  // Save new user
  users.push({ name, email, password });
  localStorage.setItem("users", JSON.stringify(users));

  alert("Signup successful! Please login.");
  showLogin();
}

// Login function
function login() {
  let email = document.getElementById("loginEmail").value.trim();
  let password = document.getElementById("loginPassword").value.trim();

  let users = JSON.parse(localStorage.getItem("users")) || [];
  let user = users.find(u => u.email === email && u.password === password);

  if (user) {
    alert("Welcome back, " + user.name + "!");
    // Example redirect (replace with your main page)
    window.location.href = "home.html"; 
  } else {
    alert("Invalid email or password.");
  }
}

// Forgot password
function forgotPassword() {
  let email = document.getElementById("forgotEmail").value.trim();
  let users = JSON.parse(localStorage.getItem("users")) || [];
  let user = users.find(u => u.email === email);

  if (user) {
    alert("Password reset for " + email + " ( real system would send email).");
  } else {
    alert("No account found with this email.");
  }
}
