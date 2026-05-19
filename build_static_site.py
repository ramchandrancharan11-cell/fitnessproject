import os
import re

# 1. READ APP.PY EXERCISES TO COMPILE AS JS CONSTANT
with open('app.py', 'r', encoding='utf-8') as f:
    app_content = f.read()

# Extract the exercises block from app.py
exercises_block_match = re.search(r'exercises = \[(.*?)\]\s*# Weight Loss', app_content, re.DOTALL)
if not exercises_block_match:
    # Try alternate match if the first fails
    exercises_block_match = re.search(r'exercises = \[(.*?)\]', app_content, re.DOTALL)

exercises_str = exercises_block_match.group(1) if exercises_block_match else ""

# Parse exercise objects
exercise_pattern = r'Exercise\(name="(.*?)",\s*duration=(\d+),\s*instructions="(.*?)",\s*category="(.*?)",\s*difficulty="(.*?)",\s*calories_per_min=(.*?)\)'
matches = re.findall(exercise_pattern, app_content)

js_exercises = []
for idx, match in enumerate(matches):
    name, duration, instructions, category, difficulty, cpm = match
    # Clean single quotes for JS compatibility
    instructions = instructions.replace('"', '\\"')
    js_exercises.append({
        "id": idx + 1,
        "name": name,
        "duration": int(duration),
        "instructions": instructions,
        "category": category,
        "difficulty": difficulty,
        "calories_per_min": float(cpm)
    })

# Convert to JS code string
js_database_str = "const EXERCISES_DATABASE = " + str(js_exercises) + ";\n\n"

# 2. READ AND PATCH static/js/main.js
with open('static/js/main.js', 'r', encoding='utf-8') as f:
    js_content = f.read()

# Make DOMContentLoaded path checks robust for static files (*.html)
js_content = js_content.replace(
    "if (goal && window.location.pathname === '/workouts') {",
    "if (goal && (window.location.pathname.endsWith('/workouts') || window.location.pathname.endsWith('/workouts.html'))) {"
)
js_content = js_content.replace(
    "if (window.location.pathname === '/progress') {",
    "if (window.location.pathname.endsWith('/progress') || window.location.pathname.endsWith('/progress.html')) {"
)
js_content = js_content.replace(
    "if (window.location.pathname === '/about' || window.location.pathname === '/') {",
    "if (window.location.pathname.endsWith('/about') || window.location.pathname.endsWith('/about.html') || window.location.pathname.endsWith('/') || window.location.pathname.endsWith('/index.html')) {"
)

# Robust highlightNavLink
old_highlight = """function highlightNavLink() {
    const path = window.location.pathname;
    if (path === '/') document.getElementById('nav-home')?.classList.add('active');
    if (path === '/workouts') document.getElementById('nav-workouts')?.classList.add('active');
    if (path === '/progress') document.getElementById('nav-progress')?.classList.add('active');
}"""

new_highlight = """function highlightNavLink() {
    const path = window.location.pathname;
    if (path.endsWith('/') || path.endsWith('/index.html')) document.getElementById('nav-home')?.classList.add('active');
    if (path.endsWith('/workouts') || path.endsWith('/workouts.html')) document.getElementById('nav-workouts')?.classList.add('active');
    if (path.endsWith('/progress') || path.endsWith('/progress.html')) document.getElementById('nav-progress')?.classList.add('active');
    if (path.endsWith('/plans') || path.endsWith('/plans.html')) document.getElementById('nav-plans')?.classList.add('active');
    if (path.endsWith('/bmi') || path.endsWith('/bmi.html')) document.getElementById('nav-bmi')?.classList.add('active');
    if (path.endsWith('/nutrition') || path.endsWith('/nutrition.html')) document.getElementById('nav-nutrition')?.classList.add('active');
    if (path.endsWith('/about') || path.endsWith('/about.html')) document.getElementById('nav-about')?.classList.add('active');
    if (path.endsWith('/contact') || path.endsWith('/contact.html')) document.getElementById('nav-contact')?.classList.add('active');
}"""
js_content = js_content.replace(old_highlight, new_highlight)

# Patch loadExercises API call
old_load_exercises = """async function loadExercises(category) {
    currentCategory = category;
    const container = document.getElementById('exercise-container');
    const selection = document.getElementById('goal-selection');
    const toolbar = document.getElementById('workout-toolbar');
    const title = document.getElementById('workout-title');
    const subtitle = document.getElementById('workout-subtitle');

    if (!container) return;

    title.innerText = `${category} Exercises`;
    subtitle.innerText = 'Focus on these moves for best results.';
    selection.style.display = 'none';
    toolbar.style.display = 'flex';
    container.style.display = 'grid';
    container.innerHTML = '<p style="grid-column: 1/-1; text-align: center;">Fetching exercises...</p>';

    try {
        const response = await fetch(`/api/exercises/${category}`);
        allExercises = await response.json();
        renderExercises(allExercises);
    } catch (err) {
        container.innerHTML = '<p>Error loading exercises. Please try again.</p>';
    }
}"""

new_load_exercises = """async function loadExercises(category) {
    currentCategory = category;
    const container = document.getElementById('exercise-container');
    const selection = document.getElementById('goal-selection');
    const toolbar = document.getElementById('workout-toolbar');
    const title = document.getElementById('workout-title');
    const subtitle = document.getElementById('workout-subtitle');

    if (!container) return;

    title.innerText = `${category} Exercises`;
    subtitle.innerText = 'Focus on these moves for best results.';
    selection.style.display = 'none';
    toolbar.style.display = 'flex';
    container.style.display = 'grid';
    container.innerHTML = '<p style="grid-column: 1/-1; text-align: center;">Fetching exercises...</p>';

    try {
        // Fetch from local static DB
        allExercises = EXERCISES_DATABASE.filter(ex => ex.category === category);
        renderExercises(allExercises);
    } catch (err) {
        container.innerHTML = '<p>Error loading exercises. Please try again.</p>';
    }
}"""
js_content = js_content.replace(old_load_exercises, new_load_exercises)

# Patch completeWorkout API call
old_complete_workout = """        try {
            await fetch('/api/history', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name: exerciseData.name, duration: exerciseData.duration, category: exerciseData.category })
            });
        } catch (err) { console.error('Save failed', err); }"""

new_complete_workout = """        try {
            let history = JSON.parse(localStorage.getItem('workout_history') || '[]');
            history.unshift({
                exercise_name: exerciseData.name,
                duration_completed: exerciseData.duration,
                category: exerciseData.category,
                timestamp: new Date().toISOString()
            });
            localStorage.setItem('workout_history', JSON.stringify(history));
        } catch (err) { console.error('Save failed', err); }"""
js_content = js_content.replace(old_complete_workout, new_complete_workout)

# Patch finishCircuit API call
old_finish_circuit = """    try {
        await fetch('/api/history/batch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                exercises: circuitResults.map(e => ({
                    name: e.name, duration: e.duration, category: e.category
                }))
            })
        });
    } catch (err) { console.error('Batch save failed', err); }"""

new_finish_circuit = """    try {
        let history = JSON.parse(localStorage.getItem('workout_history') || '[]');
        circuitResults.forEach(ex => {
            history.unshift({
                exercise_name: ex.name,
                duration_completed: ex.duration,
                category: ex.category,
                timestamp: new Date().toISOString()
            });
        });
        localStorage.setItem('workout_history', JSON.stringify(history));
    } catch (err) { console.error('Batch save failed', err); }"""
js_content = js_content.replace(old_finish_circuit, new_finish_circuit)

# Patch loadHistory API call
old_load_history = """async function loadHistory() {
    const container = document.getElementById('history-container');
    if (!container) return;

    try {
        const response = await fetch('/api/history/list');
        const history = await response.json();

        if (history.length === 0) {
            container.innerHTML = '<p style="text-align: center; color: var(--text-muted);">No workouts recorded yet. Start today!</p>';
            return;
        }

        container.innerHTML = history.map(h => `
            <div class="history-item" style="display: flex; align-items: center;">
                <div style="flex-grow: 1;">
                    <h4 style="margin-bottom: 0.2rem;">${h.exercise_name}</h4>
                    <span style="font-size: 0.8rem; color: var(--text-muted);">${h.timestamp}</span>
                </div>
                <div style="text-align: right;">
                    <div style="color: var(--primary); font-weight: 600;">${h.duration}s</div>
                    <div style="font-size: 0.75rem; color: var(--text-muted);">${h.category}</div>
                </div>
            </div>
        `).join('');
    } catch (err) {
        container.innerHTML = '<p>Error loading history.</p>';
    }
}"""

new_load_history = """async function loadHistory() {
    const container = document.getElementById('history-container');
    if (!container) return;

    try {
        let history = JSON.parse(localStorage.getItem('workout_history') || '[]');
        const formattedHistory = history.map(h => {
            let dateObj = new Date(h.timestamp);
            let dateStr = dateObj.getFullYear() + '-' + 
                         String(dateObj.getMonth() + 1).padStart(2, '0') + '-' + 
                         String(dateObj.getDate()).padStart(2, '0') + ' ' + 
                         String(dateObj.getHours()).padStart(2, '0') + ':' + 
                         String(dateObj.getMinutes()).padStart(2, '0');
            return {
                exercise_name: h.exercise_name,
                duration: h.duration_completed,
                timestamp: dateStr,
                category: h.category
            };
        });

        if (formattedHistory.length === 0) {
            container.innerHTML = '<p style="text-align: center; color: var(--text-muted);">No workouts recorded yet. Start today!</p>';
            return;
        }

        container.innerHTML = formattedHistory.map(h => `
            <div class="history-item" style="display: flex; align-items: center;">
                <div style="flex-grow: 1;">
                    <h4 style="margin-bottom: 0.2rem;">${h.exercise_name}</h4>
                    <span style="font-size: 0.8rem; color: var(--text-muted);">${h.timestamp}</span>
                </div>
                <div style="text-align: right;">
                    <div style="color: var(--primary); font-weight: 600;">${h.duration}s</div>
                    <div style="font-size: 0.75rem; color: var(--text-muted);">${h.category}</div>
                </div>
            </div>
        `).join('');
    } catch (err) {
        container.innerHTML = '<p>Error loading history.</p>';
    }
}"""
js_content = js_content.replace(old_load_history, new_load_history)

# Patch clearHistory API call
old_clear_history = """async function clearHistory() {
    if (!confirm("Are you sure you want to clear all workout history? This cannot be undone.")) return;

    try {
        await fetch('/api/history/clear', { method: 'POST' });
        loadStats();
        loadHistory();
    } catch (err) {
        console.error('Error clearing history', err);
    }
}"""

new_clear_history = """async function clearHistory() {
    if (!confirm("Are you sure you want to clear all workout history? This cannot be undone.")) return;

    try {
        localStorage.removeItem('workout_history');
        loadStats();
        loadHistory();
    } catch (err) {
        console.error('Error clearing history', err);
    }
}"""
js_content = js_content.replace(old_clear_history, new_clear_history)

# Patch loadStats API call
old_load_stats = """async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();

        // Update Top Cards
        document.getElementById('p-total').innerText = stats.total_workouts || 0;
        document.getElementById('p-streak').innerText = stats.streak || 0;

        const totalSec = stats.total_time || 0;
        const mins = Math.floor(totalSec / 60);
        document.getElementById('p-time').innerHTML = `${mins}<span style="font-size:0.9rem;"> min</span>`;
        document.getElementById('p-fav').innerText = stats.favorite_category || "—";

        // Render Weekly Chart
        renderWeeklyChart(stats.weekly_data);

        // Render Category Breakdown
        renderCategoryBreakdown(stats.category_breakdown);
    } catch (err) {
        console.error('Error loading stats', err);
    }
}"""

new_load_stats = """async function loadStats() {
    try {
        let history = JSON.parse(localStorage.getItem('workout_history') || '[]');
        
        // Calculate total workouts
        const totalWorkouts = history.length;
        
        // Calculate total time
        const totalTime = history.reduce((sum, h) => sum + h.duration_completed, 0);
        
        // Calculate favorite category
        let categoryCounts = {};
        history.forEach(h => {
            categoryCounts[h.category] = (categoryCounts[h.category] || 0) + 1;
        });
        let favoriteCategory = "—";
        let maxCatCount = 0;
        for (let cat in categoryCounts) {
            if (categoryCounts[cat] > maxCatCount) {
                maxCatCount = categoryCounts[cat];
                favoriteCategory = cat;
            }
        }
        
        // Calculate day streak (consecutive days with workouts)
        let streak = 0;
        let uniqueDates = [...new Set(history.map(h => h.timestamp.split('T')[0]))].sort().reverse();
        if (uniqueDates.length > 0) {
            let todayStr = new Date().toISOString().split('T')[0];
            let prevDate = new Date(todayStr);
            
            let firstWorkoutDate = new Date(uniqueDates[0]);
            let diffTime = Math.abs(prevDate - firstWorkoutDate);
            let diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
            
            if (diffDays <= 1) {
                let currentStreakDate = firstWorkoutDate;
                streak = 1;
                for (let i = 1; i < uniqueDates.length; i++) {
                    let nextDate = new Date(uniqueDates[i]);
                    let dayDiff = (currentStreakDate - nextDate) / (1000 * 60 * 60 * 24);
                    if (dayDiff <= 1.1) {
                        streak++;
                        currentStreakDate = nextDate;
                    } else {
                        break;
                    }
                }
            }
        }
        
        // Calculate Weekly data (last 7 days counts)
        let weeklyData = {};
        for (let i = 0; i < 7; i++) {
            let d = new Date();
            d.setDate(d.getDate() - (6 - i));
            let dateStr = d.toISOString().split('T')[0];
            weeklyData[dateStr] = 0;
        }
        history.forEach(h => {
            let dateStr = h.timestamp.split('T')[0];
            if (weeklyData[dateStr] !== undefined) {
                weeklyData[dateStr]++;
            }
        });
        
        const stats = {
            total_workouts: totalWorkouts,
            total_time: totalTime,
            streak: streak,
            favorite_category: favoriteCategory,
            category_breakdown: categoryCounts,
            weekly_data: weeklyData
        };

        // Update Top Cards
        document.getElementById('p-total').innerText = stats.total_workouts || 0;
        document.getElementById('p-streak').innerText = stats.streak || 0;

        const totalSec = stats.total_time || 0;
        const mins = Math.floor(totalSec / 60);
        document.getElementById('p-time').innerHTML = `${mins}<span style="font-size:0.9rem;"> min</span>`;
        document.getElementById('p-fav').innerText = stats.favorite_category || "—";

        // Render Weekly Chart
        renderWeeklyChart(stats.weekly_data);

        // Render Category Breakdown
        renderCategoryBreakdown(stats.category_breakdown);
    } catch (err) {
        console.error('Error loading stats', err);
    }
}"""
js_content = js_content.replace(old_load_stats, new_load_stats)

# Patch submitContact API call
old_submit_contact = """function submitContact(event) {
    event.preventDefault();
    const btn = document.getElementById('contact-submit-btn');
    const status = document.getElementById('contact-status');
    const form = document.getElementById('contact-form');

    if (!btn || !status || !form) return;

    // Get input values
    const name = document.getElementById('contact-name').value;
    const email = document.getElementById('contact-email').value;
    const subject = document.getElementById('contact-subject').value;
    const message = document.getElementById('contact-message').value;

    // Show loading state
    const originalText = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-circle-notch fa-spin"></i> Sending...';

    // POST to backend API
    fetch('/api/contact', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ name, email, subject, message })
    })
    .then(res => {
        if (!res.ok) throw new Error('Network response was not ok');
        return res.json();
    })
    .then(data => {
        // Clear inputs
        form.reset();
        btn.disabled = false;
        btn.innerHTML = originalText;

        // Display success banner
        status.innerHTML = `
            <div class="contact-success-banner">
                <i class="fas fa-check-circle"></i>
                <div>
                    <h4>Message Sent!</h4>
                    <p>${data.message || 'Thank you for reaching out. We will get back to you within 24 hours.'}</p>
                </div>
            </div>
        `;
    })
    .catch(err => {
        console.error(err);
        btn.disabled = false;
        btn.innerHTML = originalText;

        // Display failure banner
        status.innerHTML = `
            <div class="contact-success-banner" style="background: rgba(244,63,94,0.15); border-color: rgba(244,63,94,0.25);">
                <i class="fas fa-exclamation-circle" style="color: #f43f5e;"></i>
                <div>
                    <h4>Submission Failed</h4>
                    <p>There was an error sending your message. Please check your connection and try again.</p>
                </div>
            </div>
        `;
    });
}"""

new_submit_contact = """function submitContact(event) {
    event.preventDefault();
    const btn = document.getElementById('contact-submit-btn');
    const status = document.getElementById('contact-status');
    const form = document.getElementById('contact-form');

    if (!btn || !status || !form) return;

    // Get input values
    const name = document.getElementById('contact-name').value;
    const email = document.getElementById('contact-email').value;
    const subject = document.getElementById('contact-subject').value;
    const message = document.getElementById('contact-message').value;

    // Show loading state
    const originalText = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-circle-notch fa-spin"></i> Sending...';

    // Mock client-side contact submission
    setTimeout(() => {
        try {
            let contacts = JSON.parse(localStorage.getItem('contact_messages') || '[]');
            contacts.push({ name, email, subject, message, timestamp: new Date().toISOString() });
            localStorage.setItem('contact_messages', JSON.stringify(contacts));
        } catch (e) {}

        form.reset();
        btn.disabled = false;
        btn.innerHTML = originalText;

        status.innerHTML = `
            <div class="contact-success-banner">
                <i class="fas fa-check-circle"></i>
                <div>
                    <h4>Message Sent!</h4>
                    <p>Thank you for reaching out. We will get back to you within 24 hours.</p>
                </div>
            </div>
        `;
    }, 800);
}"""
js_content = js_content.replace(old_submit_contact, new_submit_contact)

# Combine constant exercises database with patched main.js
patched_js_content = js_database_str + js_content

with open('static/js/main.js', 'w', encoding='utf-8') as f:
    f.write(patched_js_content)

print("static/js/main.js patched with client-side database and local storage APIs successfully!")
