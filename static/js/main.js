// ═══ Global State ═══
let currentTimer = null;
let timeLeft = 0;
let totalDuration = 0;
let timerRunning = false;
let currentExercise = null;
let currentCategory = '';
let allExercises = [];
let activeDifficulty = 'All';

// Queue / Circuit
let workoutQueue = [];
let circuitMode = false;
let circuitIndex = 0;
let circuitResults = [];

// Rest timer
let restTimer = null;
let restTimeLeft = 0;
let restTotalTime = 15;

// SVG ring circumference (2 * PI * 90)
const CIRCUMFERENCE = 565.48;

// Motivational quotes
const QUOTES = [
    "You're unstoppable! Keep pushing forward.",
    "Sweat today, shine tomorrow!",
    "That was incredible — you're getting stronger!",
    "Champions are made in the moments no one is watching.",
    "Discipline is choosing between what you want now and what you want most.",
    "Your body can stand almost anything. It's your mind you have to convince.",
    "The only bad workout is the one that didn't happen!"
];

// ═══ Initialize ═══
document.addEventListener('DOMContentLoaded', () => {
    highlightNavLink();
    const params = new URLSearchParams(window.location.search);
    const goal = params.get('goal');
    if (goal && window.location.pathname === '/workouts') {
        loadExercises(goal);
    }
    if (window.location.pathname === '/progress') {
        loadHistory();
    }
});

function highlightNavLink() {
    const path = window.location.pathname;
    if (path === '/') document.getElementById('nav-home')?.classList.add('active');
    if (path === '/workouts') document.getElementById('nav-workouts')?.classList.add('active');
    if (path === '/progress') document.getElementById('nav-progress')?.classList.add('active');
}

// ═══ Exercise Loading ═══
async function loadExercises(category) {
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
}

function renderExercises(exercises) {
    const container = document.getElementById('exercise-container');
    const noResults = document.getElementById('no-results');

    if (exercises.length === 0) {
        container.style.display = 'none';
        noResults.style.display = 'block';
        return;
    }
    container.style.display = 'grid';
    noResults.style.display = 'none';

    container.innerHTML = exercises.map(ex => {
        const diffClass = ex.difficulty.toLowerCase();
        const inQueue = workoutQueue.some(q => q.id === ex.id);
        const calEst = Math.round(ex.calories_per_min * (ex.duration / 60));
        return `
            <div class="ex-card" data-name="${ex.name.toLowerCase()}" data-difficulty="${ex.difficulty}">
                <div class="ex-header">
                    <h3>${ex.name}</h3>
                    <span class="ex-duration">${ex.duration}s</span>
                </div>
                <div class="ex-meta">
                    <span class="diff-badge ${diffClass}">${ex.difficulty}</span>
                    <span style="color: var(--text-muted); font-size:0.8rem;"><i class="fas fa-fire-flame-curved" style="color:#f59e0b;"></i> ~${calEst} cal</span>
                </div>
                <p style="color: var(--text-muted); font-size: 0.9rem; margin-bottom: 1rem; flex:1;">${ex.instructions}</p>
                <div class="ex-card-actions">
                    <button class="btn btn-primary btn-sm" onclick="startExercise('${ex.name.replace(/'/g, "\\'")}', ${ex.duration}, '${ex.instructions.replace(/'/g, "\\'")}', ${ex.calories_per_min})">
                        <i class="fas fa-play"></i> Start
                    </button>
                    <button class="btn-add-queue ${inQueue ? 'added' : ''}" id="queue-btn-${ex.id}" onclick="toggleQueue(${ex.id}, '${ex.name.replace(/'/g, "\\'")}', ${ex.duration}, '${ex.instructions.replace(/'/g, "\\'")}', ${ex.calories_per_min})">
                        <i class="fas ${inQueue ? 'fa-check' : 'fa-plus'}"></i> ${inQueue ? 'Added' : 'Queue'}
                    </button>
                </div>
            </div>`;
    }).join('');
}

// ═══ Search & Filter ═══
function filterExercises() {
    const query = document.getElementById('exercise-search').value.toLowerCase();
    const clearBtn = document.getElementById('search-clear-btn');
    clearBtn.style.display = query ? 'block' : 'none';

    const filtered = allExercises.filter(ex => {
        const matchName = ex.name.toLowerCase().includes(query);
        const matchDiff = activeDifficulty === 'All' || ex.difficulty === activeDifficulty;
        return matchName && matchDiff;
    });
    renderExercises(filtered);
}

function clearSearch() {
    document.getElementById('exercise-search').value = '';
    document.getElementById('search-clear-btn').style.display = 'none';
    filterExercises();
}

function setDifficultyFilter(difficulty, btn) {
    activeDifficulty = difficulty;
    document.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
    btn.classList.add('active');
    filterExercises();
}

// ═══ Back to Categories ═══
function backToCategories() {
    document.getElementById('goal-selection').style.display = 'grid';
    document.getElementById('workout-toolbar').style.display = 'none';
    document.getElementById('exercise-container').style.display = 'none';
    document.getElementById('no-results').style.display = 'none';
    document.getElementById('workout-title').innerText = 'Choose Your Goal';
    document.getElementById('workout-subtitle').innerText = 'Select a category to see recommended exercises.';
    document.getElementById('exercise-search').value = '';
    activeDifficulty = 'All';
    document.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
    document.querySelector('.filter-chip[data-difficulty="All"]')?.classList.add('active');
    allExercises = [];
}

// ═══ Workout Queue ═══
function toggleQueue(id, name, duration, instructions, cpm) {
    const idx = workoutQueue.findIndex(q => q.id === id);
    if (idx > -1) {
        workoutQueue.splice(idx, 1);
    } else {
        workoutQueue.push({ id, name, duration, instructions, calories_per_min: cpm });
    }
    updateQueueUI();
    // Update button state in exercise cards
    const btn = document.getElementById(`queue-btn-${id}`);
    if (btn) {
        const inQueue = workoutQueue.some(q => q.id === id);
        btn.className = `btn-add-queue ${inQueue ? 'added' : ''}`;
        btn.innerHTML = `<i class="fas ${inQueue ? 'fa-check' : 'fa-plus'}"></i> ${inQueue ? 'Added' : 'Queue'}`;
    }
}

function updateQueueUI() {
    const panel = document.getElementById('queue-panel');
    const badge = document.getElementById('queue-badge');
    const items = document.getElementById('queue-items');
    const empty = document.getElementById('queue-empty');
    const actions = document.getElementById('queue-actions');
    const totalTimeEl = document.getElementById('queue-total-time');
    const totalCalEl = document.getElementById('queue-total-cal');

    if (workoutQueue.length === 0) {
        panel.style.display = 'none';
        return;
    }

    panel.style.display = 'block';
    badge.textContent = workoutQueue.length;
    empty.style.display = 'none';
    actions.style.display = 'block';

    items.innerHTML = workoutQueue.map((q, i) => `
        <div class="queue-item">
            <div class="queue-item-info">
                <span class="queue-item-num">${i + 1}</span>
                <span>${q.name}</span>
            </div>
            <button class="queue-item-remove" onclick="removeFromQueue(${i})">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `).join('');

    const totalSec = workoutQueue.reduce((s, q) => s + q.duration, 0);
    const mins = Math.floor(totalSec / 60);
    const secs = totalSec % 60;
    totalTimeEl.textContent = `${mins}:${secs.toString().padStart(2, '0')}`;

    const totalCal = workoutQueue.reduce((s, q) => s + Math.round(q.calories_per_min * (q.duration / 60)), 0);
    totalCalEl.textContent = totalCal;
}

function removeFromQueue(index) {
    const removed = workoutQueue.splice(index, 1)[0];
    updateQueueUI();
    const btn = document.getElementById(`queue-btn-${removed.id}`);
    if (btn) {
        btn.className = 'btn-add-queue';
        btn.innerHTML = '<i class="fas fa-plus"></i> Queue';
    }
}

function clearQueue() {
    const ids = workoutQueue.map(q => q.id);
    workoutQueue = [];
    updateQueueUI();
    ids.forEach(id => {
        const btn = document.getElementById(`queue-btn-${id}`);
        if (btn) {
            btn.className = 'btn-add-queue';
            btn.innerHTML = '<i class="fas fa-plus"></i> Queue';
        }
    });
}

function toggleQueueExpand() {
    document.getElementById('queue-panel').classList.toggle('collapsed');
}

// ═══ Circuit Mode ═══
function startCircuit() {
    if (workoutQueue.length === 0) return;
    circuitMode = true;
    circuitIndex = 0;
    circuitResults = [];
    playCircuitExercise();
}

function playCircuitExercise() {
    const ex = workoutQueue[circuitIndex];
    document.getElementById('circuit-progress').style.display = 'block';
    document.getElementById('circuit-current').textContent = circuitIndex + 1;
    document.getElementById('circuit-total').textContent = workoutQueue.length;
    document.getElementById('circuit-progress-fill').style.width =
        `${((circuitIndex) / workoutQueue.length) * 100}%`;
    startExercise(ex.name, ex.duration, ex.instructions, ex.calories_per_min);
}

// ═══ Timer Logic ═══
function startExercise(name, duration, instructions, cpm) {
    currentExercise = { name, duration, instructions, calories_per_min: cpm || 5 };
    timeLeft = duration;
    totalDuration = duration;
    timerRunning = false;

    document.getElementById('current-ex-name').innerText = name;
    document.getElementById('current-ex-instructions').innerText = instructions || '';
    updateTimerDisplay();
    updateProgressRing();

    const ring = document.getElementById('timer-progress-ring');
    ring.classList.remove('warning', 'danger', 'pulse');

    document.getElementById('timer-modal').style.display = 'flex';
    const btn = document.getElementById('timer-btn');
    btn.innerHTML = '<i class="fas fa-play"></i> Start';
    btn.style.display = 'flex';
    document.getElementById('timer-label').textContent = 'READY';
}

function toggleTimer() {
    const btn = document.getElementById('timer-btn');
    if (timerRunning) {
        clearInterval(currentTimer);
        btn.innerHTML = '<i class="fas fa-play"></i> Resume';
        document.getElementById('timer-label').textContent = 'PAUSED';
    } else {
        document.getElementById('timer-label').textContent = 'GO!';
        btn.innerHTML = '<i class="fas fa-pause"></i> Pause';
        currentTimer = setInterval(() => {
            timeLeft--;
            updateTimerDisplay();
            updateProgressRing();
            updateRingColor();
            if (timeLeft <= 0) {
                completeWorkout();
            }
        }, 1000);
    }
    timerRunning = !timerRunning;
}

function updateTimerDisplay() {
    const mins = Math.floor(timeLeft / 60);
    const secs = timeLeft % 60;
    document.getElementById('timer-val').innerText =
        `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

function updateProgressRing() {
    const ring = document.getElementById('timer-progress-ring');
    const progress = timeLeft / totalDuration;
    const offset = CIRCUMFERENCE * (1 - progress);
    ring.style.strokeDashoffset = offset;
}

function updateRingColor() {
    const ring = document.getElementById('timer-progress-ring');
    const pct = timeLeft / totalDuration;
    ring.classList.remove('warning', 'danger', 'pulse');
    if (pct <= 0.15) {
        ring.classList.add('danger', 'pulse');
    } else if (pct <= 0.35) {
        ring.classList.add('warning');
    }
}

async function completeWorkout() {
    clearInterval(currentTimer);
    timerRunning = false;
    document.getElementById('timer-val').innerText = "DONE!";
    document.getElementById('timer-label').textContent = '🎉';
    document.getElementById('timer-btn').style.display = 'none';

    const exerciseData = {
        name: currentExercise.name,
        duration: currentExercise.duration,
        category: currentCategory,
        calories_per_min: currentExercise.calories_per_min
    };

    if (circuitMode) {
        circuitResults.push(exerciseData);
        setTimeout(() => {
            closeTimerSilent();
            circuitIndex++;
            if (circuitIndex < workoutQueue.length) {
                showRestTimer(workoutQueue[circuitIndex].name);
            } else {
                finishCircuit();
            }
        }, 800);
    } else {
        try {
            await fetch('/api/history', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name: exerciseData.name, duration: exerciseData.duration, category: exerciseData.category })
            });
        } catch (err) { console.error('Save failed', err); }

        setTimeout(() => {
            closeTimerSilent();
            showSummary([exerciseData]);
        }, 800);
    }
}

function closeTimer() {
    clearInterval(currentTimer);
    timerRunning = false;
    circuitMode = false;
    document.getElementById('timer-modal').style.display = 'none';
    document.getElementById('timer-btn').style.display = 'flex';
    document.getElementById('circuit-progress').style.display = 'none';
}

function closeTimerSilent() {
    clearInterval(currentTimer);
    document.getElementById('timer-modal').style.display = 'none';
    document.getElementById('timer-btn').style.display = 'flex';
}

function skipTimer() {
    timeLeft = 0;
    updateTimerDisplay();
    updateProgressRing();
    completeWorkout();
}

// ═══ Rest Timer ═══
function showRestTimer(nextName) {
    restTimeLeft = restTotalTime;
    document.getElementById('rest-next-exercise').textContent = nextName;
    document.getElementById('rest-timer-val').textContent = restTimeLeft;
    document.getElementById('rest-bar-fill').style.width = '100%';
    document.getElementById('rest-modal').style.display = 'flex';

    restTimer = setInterval(() => {
        restTimeLeft--;
        document.getElementById('rest-timer-val').textContent = restTimeLeft;
        document.getElementById('rest-bar-fill').style.width =
            `${(restTimeLeft / restTotalTime) * 100}%`;
        if (restTimeLeft <= 0) {
            skipRest();
        }
    }, 1000);
}

function skipRest() {
    clearInterval(restTimer);
    document.getElementById('rest-modal').style.display = 'none';
    playCircuitExercise();
}

function extendRest() {
    restTimeLeft += 10;
    restTotalTime += 10;
}

// ═══ Circuit Finish ═══
async function finishCircuit() {
    // Save all at once
    try {
        await fetch('/api/history/batch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                exercises: circuitResults.map(e => ({
                    name: e.name, duration: e.duration, category: e.category
                }))
            })
        });
    } catch (err) { console.error('Batch save failed', err); }

    showSummary(circuitResults);
    circuitMode = false;
    circuitIndex = 0;
    document.getElementById('circuit-progress').style.display = 'none';
    clearQueue();
}

// ═══ Workout Summary ═══
function showSummary(results) {
    const totalEx = results.length;
    const totalSec = results.reduce((s, r) => s + r.duration, 0);
    const mins = Math.floor(totalSec / 60);
    const secs = totalSec % 60;
    const totalCal = results.reduce((s, r) => s + Math.round((r.calories_per_min || 5) * (r.duration / 60)), 0);

    document.getElementById('summary-exercises').textContent = totalEx;
    document.getElementById('summary-time').textContent = `${mins}:${secs.toString().padStart(2, '0')}`;
    document.getElementById('summary-calories').textContent = totalCal;
    document.getElementById('summary-cat-name').textContent = currentCategory;
    document.getElementById('summary-quote').textContent = QUOTES[Math.floor(Math.random() * QUOTES.length)];
    document.getElementById('summary-modal').style.display = 'flex';
}

function closeSummary() {
    document.getElementById('summary-modal').style.display = 'none';
}

function closeSummaryAndGoProgress() {
    document.getElementById('summary-modal').style.display = 'none';
    window.location.href = '/progress';
}

// ═══ History Logic ═══
async function loadHistory() {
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
}

// ═══ Mobile Menu ═══
function toggleMobileMenu() {
    const nav = document.getElementById('nav-links');
    if (nav) nav.classList.toggle('show');
}

// ═══ Guide Modal Logic ═══
function openGuideModal(imgSrc, title) {
    const modal = document.getElementById('guide-modal');
    const modalImg = document.getElementById('guide-modal-img');
    const modalTitle = document.getElementById('guide-modal-title');
    if (modal && modalImg && modalTitle) {
        modalImg.src = imgSrc;
        modalTitle.innerText = title;
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    }
}

function closeGuideModal() {
    const modal = document.getElementById('guide-modal');
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
}

// ═══ Close modals on outside click ═══
window.onclick = function(event) {
    const guideModal = document.getElementById('guide-modal');
    if (event.target == guideModal) closeGuideModal();

    const helpModal = document.getElementById('help-modal');
    if (event.target == helpModal) toggleHelpModal();
};

// ═══ Help Desk Logic ═══
function toggleHelpModal() {
    const modal = document.getElementById('help-modal');
    if (modal) {
        const isHidden = modal.style.display === 'none' || modal.style.display === '';
        modal.style.display = isHidden ? 'flex' : 'none';
        document.body.style.overflow = isHidden ? 'hidden' : 'auto';
    }
}

// ═══ BMI Calculator Logic ═══
function calculateBMI() {
    const heightCm = parseFloat(document.getElementById('bmi-height').value);
    const weightKg = parseFloat(document.getElementById('bmi-weight').value);
    const resultCard = document.getElementById('bmi-result');
    const numberDisplay = document.getElementById('bmi-number');
    const categoryDisplay = document.getElementById('bmi-category');
    const meterFill = document.getElementById('bmi-meter-fill');
    const tipsDisplay = document.getElementById('bmi-tips');

    if (!heightCm || !weightKg || heightCm <= 0 || weightKg <= 0) {
        alert("Please enter valid positive numbers for height and weight.");
        return;
    }

    const heightM = heightCm / 100;
    const bmi = weightKg / (heightM * heightM);
    
    let category = '';
    let color = '';
    let fillPct = 0;
    let tip = '';

    if (bmi < 18.5) {
        category = 'Underweight';
        color = '#38bdf8';
        fillPct = (bmi / 18.5) * 25; // 0-25%
        tip = "You might need to gain some weight. Consult a healthcare provider and focus on nutrient-dense foods.";
    } else if (bmi >= 18.5 && bmi < 25) {
        category = 'Normal';
        color = '#4ade80';
        fillPct = 25 + ((bmi - 18.5) / 6.5) * 25; // 25-50%
        tip = "Great job! You are in a healthy weight range. Keep up the balanced diet and active lifestyle.";
    } else if (bmi >= 25 && bmi < 30) {
        category = 'Overweight';
        color = '#fbbf24';
        fillPct = 50 + ((bmi - 25) / 5) * 25; // 50-75%
        tip = "You are slightly above the healthy range. Consider adjusting your diet and incorporating more cardio.";
    } else {
        category = 'Obese';
        color = '#f43f5e';
        fillPct = 75 + Math.min(((bmi - 30) / 10) * 25, 25); // 75-100%
        tip = "Your BMI indicates obesity. It's recommended to consult a healthcare provider for a guided fitness and nutrition plan.";
    }

    resultCard.style.display = 'block';
    numberDisplay.innerText = bmi.toFixed(1);
    numberDisplay.style.color = color;
    categoryDisplay.innerText = category;
    categoryDisplay.style.color = color;
    meterFill.style.width = `${fillPct}%`;
    meterFill.style.backgroundColor = color;
    tipsDisplay.innerText = tip;
}

// ═══ Nutrition & Hydration Logic ═══
function showDiet(goal, btn) {
    // Hide all diet plans
    document.querySelectorAll('.diet-plan').forEach(el => {
        el.style.display = 'none';
    });
    // Remove active class from buttons
    document.querySelectorAll('.nutrition-goal-btn').forEach(el => {
        el.classList.remove('active');
    });

    // Show selected plan
    const selectedPlan = document.getElementById(`diet-${goal}`);
    if (selectedPlan) selectedPlan.style.display = 'block';
    if (btn) btn.classList.add('active');
}

function toggleGlass(glassEl) {
    glassEl.classList.toggle('filled');
    const filledCount = document.querySelectorAll('.water-glass.filled').length;
    document.getElementById('water-count').innerText = `${filledCount} / 8 glasses`;
}

// ═══ Progress Tracking & Charts Logic ═══
document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname === '/progress') {
        loadStats();
    }
    if (window.location.pathname === '/about' || window.location.pathname === '/') {
        initAboutAnimations();
    }
});

async function loadStats() {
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
}

function renderWeeklyChart(weeklyData) {
    const chartContainer = document.getElementById('weekly-chart');
    if (!chartContainer || !weeklyData) return;

    // Data comes as { 'YYYY-MM-DD': count, ... }
    const dates = Object.keys(weeklyData).sort();
    let maxCount = Math.max(...Object.values(weeklyData));
    if (maxCount === 0) maxCount = 1; // Prevent div by zero

    chartContainer.innerHTML = dates.map(dateStr => {
        const count = weeklyData[dateStr];
        const heightPct = (count / maxCount) * 100;
        // Get day of week
        const d = new Date(dateStr);
        const dayName = d.toLocaleDateString('en-US', { weekday: 'short' });
        
        return `
            <div class="chart-bar-container">
                <div class="chart-bar-wrap">
                    <div class="chart-bar" style="height: ${heightPct}%"></div>
                    <div class="chart-tooltip">${count} workouts</div>
                </div>
                <div class="chart-label">${dayName}</div>
            </div>
        `;
    }).join('');
}

function renderCategoryBreakdown(catData) {
    const breakdownContainer = document.getElementById('breakdown-bars');
    if (!breakdownContainer || !catData) return;

    const categories = Object.keys(catData);
    if (categories.length === 0) {
        breakdownContainer.innerHTML = '<p style="text-align:center; color:var(--text-muted);">No data yet.</p>';
        return;
    }

    const total = Object.values(catData).reduce((a, b) => a + b, 0);

    const colors = {
        'Weight Loss': '#38bdf8',
        'Muscle Gain': '#f43f5e',
        'General Fitness': '#4ade80'
    };

    breakdownContainer.innerHTML = categories.map(cat => {
        const count = catData[cat];
        const pct = Math.round((count / total) * 100);
        const color = colors[cat] || 'var(--primary)';
        return `
            <div class="breakdown-row">
                <div class="breakdown-info">
                    <span>${cat}</span>
                    <span>${pct}% (${count})</span>
                </div>
                <div class="breakdown-bar-track">
                    <div class="breakdown-bar-fill" style="width: ${pct}%; background-color: ${color}"></div>
                </div>
            </div>
        `;
    }).join('');
}

async function clearHistory() {
    if (!confirm("Are you sure you want to clear all workout history? This cannot be undone.")) return;

    try {
        await fetch('/api/history/clear', { method: 'POST' });
        loadStats();
        loadHistory();
    } catch (err) {
        console.error('Error clearing history', err);
    }
}

// Intercept loadHistory to show/hide clear button
const originalLoadHistory = loadHistory;
loadHistory = async function() {
    await originalLoadHistory();
    const historyContainer = document.getElementById('history-container');
    const clearBtn = document.getElementById('clear-history-btn');
    if (clearBtn && historyContainer) {
        if (historyContainer.innerHTML.includes('No workouts recorded')) {
            clearBtn.style.display = 'none';
        } else {
            clearBtn.style.display = 'block';
        }
    }
};

// ═══ About Page Animations ═══
function initAboutAnimations() {
    const stats = document.querySelectorAll('.about-stat-number');
    if (stats.length === 0) return;

    const observer = new IntersectionObserver((entries, obs) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const target = entry.target;
                const targetVal = parseInt(target.getAttribute('data-target'));
                animateValue(target, 0, targetVal, 2000);
                obs.unobserve(target);
            }
        });
    }, { threshold: 0.5 });

    stats.forEach(stat => observer.observe(stat));
}

function animateValue(obj, start, end, duration) {
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        // easeOutQuart curve
        const easeProgress = 1 - Math.pow(1 - progress, 4);
        obj.innerHTML = Math.floor(easeProgress * (end - start) + start);
        if (progress < 1) {
            window.requestAnimationFrame(step);
        } else {
            obj.innerHTML = end; // Ensure exact final value
        }
    };
    window.requestAnimationFrame(step);
}

// ═══ Workout Plans Filter Logic ═══
function filterPlans(level, btn) {
    // Hide all plan cards
    document.querySelectorAll('.plan-card').forEach(card => {
        card.style.display = 'none';
        card.style.opacity = '0';
    });

    // Remove active class from all filter chips
    document.querySelectorAll('.plan-filter-btn').forEach(b => {
        b.classList.remove('active');
    });

    // Show selected level plan cards with smooth animation
    const selectedCards = document.querySelectorAll(`.plan-card[data-level="${level}"]`);
    selectedCards.forEach(card => {
        card.style.display = 'flex';
        // Force a reflow to trigger opacity transition
        void card.offsetWidth;
        card.style.opacity = '1';
    });

    // Add active class to clicked button
    if (btn) btn.classList.add('active');
}

// ═══ Contact Form & FAQ Logic ═══
function submitContact(event) {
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
}

function toggleFAQ(element) {
    // Check if current item is active
    const isActive = element.classList.contains('active');

    // Close all FAQs first
    document.querySelectorAll('.faq-item').forEach(item => {
        item.classList.remove('active');
        const ans = item.querySelector('.faq-answer');
        if (ans) ans.style.maxHeight = null;
    });

    // If it was not active, open it
    if (!isActive) {
        element.classList.add('active');
        const ans = element.querySelector('.faq-answer');
        if (ans) {
            // Set max-height to its scrollHeight for smooth transition
            ans.style.maxHeight = ans.scrollHeight + "px";
        }
    }
}


