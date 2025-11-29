// frontend/script.js

function displayResults(data) {
    const resultsDiv = document.getElementById('results');
    resultsDiv.innerHTML = '';

    if (Array.isArray(data) && data.length === 0) {
        resultsDiv.innerHTML = '<p>No tasks to display.</p>';
        return;
    }

    if (data.error) {
        resultsDiv.innerHTML = `<p style="color:red;">Error: ${data.error}</p>`;
        return;
    }

    // Check if it's a suggestion response (has 'explanation')
    const isSuggestion = data.length > 0 && data[0].hasOwnProperty('explanation');

    data.forEach(item => {
        const card = document.createElement('div');
        card.className = 'task-card';

        if (isSuggestion) {
            card.innerHTML = `
                <strong>${item.title}</strong><br>
                <span class="explanation">${item.explanation}</span>
            `;
        } else {
            // Analyze response
            const score = item.priority_score || 0;
            let priorityClass = 'priority-low';
            if (score >= 100) priorityClass = 'priority-high';
            else if (score >= 70) priorityClass = 'priority-medium';

            card.className += ' ' + priorityClass;
            card.innerHTML = `
                <strong>${item.title}</strong><br>
                Score: <b>${score}</b> | 
                Due: ${item.due_date || 'None'} | 
                Effort: ${item.estimated_hours}h | 
                Importance: ${item.importance}
            `;
        }

        resultsDiv.appendChild(card);
    });
}

async function sendToBackend(endpoint, tasks) {
    try {
        const response = await fetch(`/api/tasks/${endpoint}/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(tasks)
        });

        const result = await response.json();
        displayResults(result);
    } catch (error) {
        console.error('Fetch error:', error);
        displayResults({ error: 'Failed to connect to backend. Is the server running?' });
    }
}

document.getElementById('analyzeBtn').addEventListener('click', () => {
    const input = document.getElementById('taskInput').value.trim();
    if (!input) {
        alert('Please enter task data.');
        return;
    }
    try {
        const tasks = JSON.parse(input);
        sendToBackend('analyze', tasks);
    } catch (e) {
        displayResults({ error: 'Invalid JSON format. Please check syntax.' });
    }
});

document.getElementById('suggestBtn').addEventListener('click', () => {
    const input = document.getElementById('taskInput').value.trim();
    if (!input) {
        alert('Please enter task data.');
        return;
    }
    try {
        const tasks = JSON.parse(input);
        sendToBackend('suggest', tasks);
    } catch (e) {
        displayResults({ error: 'Invalid JSON format.' });
    }
});