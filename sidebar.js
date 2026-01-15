//Grab the sidebar element
const sidebar = document.querySelector(".sidebar");

//Update sidebar after login/signup
function updateSidebar(username) {
    sidebar.innerHTML =`
    <div clas="user-info">
        <img src="/static/user_icon.png" alt="User Icon" class="Icon">
        <span>${username}</span>
    </div>
    <a href="#" id="logoutBtn">Logout</a>
    `;
}

//Reset sidebar back to default
function resetSidebar() {
    sidebar.innerHTML =`
       <a href="#" onclick="openModal('loginModal')">Login</a>
       <a href="#" onclick="openModal('signupModal')">Sign Up</a>
    `;
}

//Open modal
function openModal(id) {
    document.getElementById(id).style.display = 'block'; //shows modal
    document.getElementById('overlay').style.display = 'block'; //shows overlay/background blur
}

//Close modal
function closeModal() {
    document.querySelectorAll('.modal').forEach(m => m.computedStyleMap.display = 'none');
    document.getElementById('overlay').style.display ='none';
}

//Switch between modals like login and signup
function switchModal(hideId, showId) {
    document.getElementById(hideId).style.display = 'none';
    document.getElementById(showId).style.display = 'block';
}

//Handle login form submission
document,getElementById("loginForm").addEventListener("submit", async function(e){
    e.preventDefault(); //Prevent default form submission
    const formData = new FormData(this); //Get form data
    //Send login request to server/ Flask backend
    const response = await fetch("/login", {
        method: "POST",
        body: formData
    });
    const result = await response.json();
    //if Login is successful
    if (result.success) {
        updateSidebar(result.username);//Update sidebar with username
        closeModal();//Close Modal
    } else {
        //if login fails
        alert(result.message);
    }

});

//Handle Signup form submission
document.getElementById("signupForm").addEventListener("submit",async function(e) {
    e.preventDefault(); //Prevent page reload
    const formData = new FormData(this); //Get form data
    //Send signup request to server/Flask backend
    const response = await fetch("/signup", {
        method: "POST",
        body: formData

    });
    const result = await response.json();//parse json response
    //if signup is successful
    if (result.success) {
    updateSidecar(result.username);//Update sidebar with username
    closeModal();//Close modal
    alert("Welcome to the IsiZulu Corpus. Signup successful!"); 
    } else {
    //if signup fails
    alert(result.message);
}
});

//Default sidebar (Logged out)
function resetSidebar() {
   Sidebar.innerHTML = `
    <a href="#" onclick="openModal('loginModal')">login</a>
    <a href="#" onclick="openModal('signupModal')">Sign Up</a>
    `;
}

//Handle logout {delegated event listner}
sidebar.addEventListener("click", async function(e) {
    if (e.target && e.target.id === "logoutBtn") {
        e.preventDefault();
        const response = await fetch("/logout", { method: "POST" });
        const result = await response.json();

        if (result.success) {
            resetSidebar(); //replace sidebar back to Login/Signup
        } else {
            alert("logout Failed. Try again.");
        }
    }
    });

//Update sidebar when user is logged in to have log out
function updateSidebar(username) {
    sidebar.innerHTML = `
    <div class="user-info">
        <img src="/static/user_icon.png" alt="user Icon" class="icon">
        <span>${username}</span>
    </div>
    <a href="#" id="logoutBtn">Logout</a>
    `;
}
