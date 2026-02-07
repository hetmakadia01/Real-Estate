// Dummy Data for Demo
let propertiesCount = 150;
let totalMoney = 500000;
let activeUsers = 75;
let agentsCount = 10;

// Display Overview Data
document.getElementById('property-count').innerText = propertiesCount;
document.getElementById('total-money').innerText = `$${totalMoney}`;
document.getElementById('active-users').innerText = activeUsers;
document.getElementById('agents-count').innerText = agentsCount;

// Toggle between sections
const sections = document.querySelectorAll('.agent-section');
document.querySelector('.dropdown-content li:nth-child(1) a').onclick = () => showSection('add-agent');
document.querySelector('.dropdown-content li:nth-child(2) a').onclick = () => showSection('all-agents');

function showSection(sectionId) {
    sections.forEach(section => {
        section.style.display = section.id === sectionId ? 'block' : 'none';
    });
}

// Handle agent form submission (basic example)
document.getElementById('agent-form').addEventListener('submit', function (event) {
    event.preventDefault();
    alert('Agent added successfully!');
});

// Load Users and Agents from database (dummy demo)
function loadUsers() {
    // Fetch users from the database (replace with real API calls)
    let users = [
        {id: 1, name: 'John Doe', email: 'john@example.com', status: 'Active'},
        {id: 2, name: 'Jane Smith', email: 'jane@example.com', status: 'Inactive'},
    ];

    let userTableBody = document.querySelector('#user-table tbody');
    users.forEach(user => {
        let row = document.createElement('tr');
        row.innerHTML = `<td>${user.id}</td><td>${user.name}</td><td>${user.email}</td><td>${user.status}</td>`;
        userTableBody.appendChild(row);
    });
}

function loadAgents() {
    // Fetch agents from the database (replace with real API calls)
    let agents = [
        {id: 1, name: 'Agent A', email: 'agentA@example.com', status: 'Active'},
        {id: 2, name: 'Agent B', email: 'agentB@example.com', status: 'Inactive'},
    ];

    let agentsTableBody = document.querySelector('#agents-table tbody');
    agents.forEach(agent => {
        let row = document.createElement('tr');
        row.innerHTML = `<td>${agent.id}</td><td>${agent.name}</td><td>${agent.email}</td><td>${agent.status}</td>`;
        agentsTableBody.appendChild(row);
    });
}

// Initialize Data
loadUsers();
loadAgents();
