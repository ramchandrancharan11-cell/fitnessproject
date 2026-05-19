from flask import Flask, render_template, jsonify, request
from models import db, Exercise, WorkoutHistory, ContactMessage
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
import os

app = Flask(__name__)
# Ensure absolute database path within Flask's instance directory to avoid path resolution errors
db_path = os.path.join(app.instance_path, 'fitness.db')
os.makedirs(app.instance_path, exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "connect_args": {"timeout": 30}
}

db.init_app(app)

def seed_data():
    exercises = [
        # Weight Loss (21)
        Exercise(name="Jumping Jacks", duration=60, instructions="Jump with legs wide and hands overhead.", category="Weight Loss", difficulty="Beginner", calories_per_min=8.0),
        Exercise(name="Mountain Climbers", duration=45, instructions="In a plank position, drive knees to chest rapidly.", category="Weight Loss", difficulty="Intermediate", calories_per_min=10.0),
        Exercise(name="Burpees", duration=30, instructions="Drop to a push-up, jump back up, and leap.", category="Weight Loss", difficulty="Advanced", calories_per_min=12.5),
        Exercise(name="High Knees", duration=45, instructions="Run in place, bringing knees as high as possible.", category="Weight Loss", difficulty="Beginner", calories_per_min=8.5),
        Exercise(name="Butt Kicks", duration=45, instructions="Jog in place, kicking heels up to glutes.", category="Weight Loss", difficulty="Beginner", calories_per_min=7.0),
        Exercise(name="Jump Squats", duration=45, instructions="Lower into a squat and jump explosively.", category="Weight Loss", difficulty="Intermediate", calories_per_min=10.0),
        Exercise(name="Plank Jacks", duration=45, instructions="In a plank, jump feet out and in like jumping jacks.", category="Weight Loss", difficulty="Intermediate", calories_per_min=9.0),
        Exercise(name="Skater Jumps", duration=45, instructions="Leap side to side, landing on one foot with a slight crouch.", category="Weight Loss", difficulty="Intermediate", calories_per_min=9.5),
        Exercise(name="Russian Twists", duration=60, instructions="Sit with knees bent, feet off floor, twist torso side to side.", category="Weight Loss", difficulty="Beginner", calories_per_min=6.0),
        Exercise(name="Bicycle Crunches", duration=60, instructions="Lie on back, alternate elbow to opposite knee.", category="Weight Loss", difficulty="Beginner", calories_per_min=6.5),
        Exercise(name="Flutter Kicks", duration=45, instructions="Lie on back, alternate small up-down kicks with straight legs.", category="Weight Loss", difficulty="Intermediate", calories_per_min=7.0),
        Exercise(name="Leg Raises", duration=60, instructions="Lie on back, lift legs to 90 degrees and lower slowly.", category="Weight Loss", difficulty="Intermediate", calories_per_min=5.5),
        Exercise(name="Shadow Boxing", duration=60, instructions="Throw punches into the air while moving light on feet.", category="Weight Loss", difficulty="Beginner", calories_per_min=8.0),
        Exercise(name="Bear Crawls", duration=45, instructions="Crawl on hands and feet, keeping hips low.", category="Weight Loss", difficulty="Intermediate", calories_per_min=9.0),
        Exercise(name="Crab Walk", duration=45, instructions="Sit, hands behind you, lift hips, and walk on hands and feet.", category="Weight Loss", difficulty="Intermediate", calories_per_min=7.5),
        Exercise(name="Side Hops", duration=45, instructions="Jump side to side over an imaginary line.", category="Weight Loss", difficulty="Beginner", calories_per_min=7.0),
        Exercise(name="Tuck Jumps", duration=30, instructions="Jump and bring knees to chest.", category="Weight Loss", difficulty="Advanced", calories_per_min=12.0),
        Exercise(name="Power Skips", duration=60, instructions="Skip high and explosively, driving knees up.", category="Weight Loss", difficulty="Intermediate", calories_per_min=9.0),
        Exercise(name="Seal Jacks", duration=60, instructions="Like jumping jacks, but clap hands in front of chest.", category="Weight Loss", difficulty="Beginner", calories_per_min=7.5),
        Exercise(name="Cross Jacks", duration=60, instructions="Like jumping jacks, but cross feet and arms in front.", category="Weight Loss", difficulty="Beginner", calories_per_min=7.5),
        Exercise(name="Fast Feet", duration=30, instructions="Run in place with very short, fast steps.", category="Weight Loss", difficulty="Beginner", calories_per_min=9.0),
        
        # Muscle Gain (21)
        Exercise(name="Push-ups", duration=60, instructions="Keep body straight, lower and raise using arms.", category="Muscle Gain", difficulty="Beginner", calories_per_min=7.0),
        Exercise(name="Squats", duration=60, instructions="Lower hips like sitting in a chair, keep back straight.", category="Muscle Gain", difficulty="Beginner", calories_per_min=6.0),
        Exercise(name="Plank", duration=60, instructions="Hold a push-up position on elbows, core tight.", category="Muscle Gain", difficulty="Beginner", calories_per_min=4.0),
        Exercise(name="Lunges", duration=60, instructions="Step forward and lower back knee toward the floor.", category="Muscle Gain", difficulty="Beginner", calories_per_min=6.0),
        Exercise(name="Diamond Push-ups", duration=45, instructions="Push-ups with hands forming a diamond under chest.", category="Muscle Gain", difficulty="Advanced", calories_per_min=8.0),
        Exercise(name="Wide-arm Push-ups", duration=45, instructions="Push-ups with hands wider than shoulders.", category="Muscle Gain", difficulty="Intermediate", calories_per_min=7.5),
        Exercise(name="Decline Push-ups", duration=45, instructions="Push-ups with feet elevated on a chair or bench.", category="Muscle Gain", difficulty="Advanced", calories_per_min=8.5),
        Exercise(name="Incline Push-ups", duration=45, instructions="Push-ups with hands on an elevated surface.", category="Muscle Gain", difficulty="Beginner", calories_per_min=5.5),
        Exercise(name="Bench Dips", duration=45, instructions="Lower and lift body using a chair or bench behind you.", category="Muscle Gain", difficulty="Intermediate", calories_per_min=6.5),
        Exercise(name="Wall Sit", duration=60, instructions="Lean against a wall in a sitting position, thighs parallel to floor.", category="Muscle Gain", difficulty="Intermediate", calories_per_min=4.0),
        Exercise(name="Glute Bridges", duration=60, instructions="Lie on back, lift hips toward ceiling, squeeze glutes.", category="Muscle Gain", difficulty="Beginner", calories_per_min=5.0),
        Exercise(name="Superman", duration=45, instructions="Lie face down, lift arms and legs off floor.", category="Muscle Gain", difficulty="Beginner", calories_per_min=4.5),
        Exercise(name="Pike Push-ups", duration=45, instructions="Hips high in a V-shape, lower head toward floor.", category="Muscle Gain", difficulty="Advanced", calories_per_min=8.0),
        Exercise(name="Calf Raises", duration=60, instructions="Stand and rise up on the balls of your feet.", category="Muscle Gain", difficulty="Beginner", calories_per_min=4.0),
        Exercise(name="Bulgarian Split Squats", duration=45, instructions="One foot on a chair behind you, squat with other leg.", category="Muscle Gain", difficulty="Advanced", calories_per_min=7.5),
        Exercise(name="Side Plank Left", duration=45, instructions="Hold plank on left elbow, body in a straight line.", category="Muscle Gain", difficulty="Intermediate", calories_per_min=4.0),
        Exercise(name="Side Plank Right", duration=45, instructions="Hold plank on right elbow, body in a straight line.", category="Muscle Gain", difficulty="Intermediate", calories_per_min=4.0),
        Exercise(name="Hollow Body Hold", duration=45, instructions="Lie on back, lift head/shoulders and legs slightly off floor.", category="Muscle Gain", difficulty="Intermediate", calories_per_min=5.0),
        Exercise(name="Bird Dog", duration=60, instructions="On hands and knees, extend opposite arm and leg.", category="Muscle Gain", difficulty="Beginner", calories_per_min=4.0),
        Exercise(name="Archer Push-ups", duration=30, instructions="Push-ups shifting weight to one arm at a time.", category="Muscle Gain", difficulty="Advanced", calories_per_min=9.0),
        Exercise(name="Walking Lunges", duration=60, instructions="Step forward into a lunge and continue walking.", category="Muscle Gain", difficulty="Intermediate", calories_per_min=6.5),
        
        # General Fitness (21)
        Exercise(name="Walking Lunges", duration=60, instructions="Step forward and lower hips until both knees are bent at 90 degrees.", category="General Fitness", difficulty="Beginner", calories_per_min=5.5),
        Exercise(name="High Knees", duration=45, instructions="Run in place, bringing knees as high as possible.", category="General Fitness", difficulty="Beginner", calories_per_min=7.0),
        Exercise(name="Bridge", duration=60, instructions="Lie on back, knees bent, lift hips toward ceiling.", category="General Fitness", difficulty="Beginner", calories_per_min=4.0),
        Exercise(name="Cat-Cow Stretch", duration=60, instructions="On hands and knees, alternate arching and rounding back.", category="General Fitness", difficulty="Beginner", calories_per_min=2.5),
        Exercise(name="Child's Pose", duration=60, instructions="Kneel and lean forward, resting forehead on floor.", category="General Fitness", difficulty="Beginner", calories_per_min=2.0),
        Exercise(name="Standing Side Stretch", duration=60, instructions="Reach one arm over head and lean to the side.", category="General Fitness", difficulty="Beginner", calories_per_min=2.5),
        Exercise(name="Arm Circles", duration=60, instructions="Extend arms and make small/large circles.", category="General Fitness", difficulty="Beginner", calories_per_min=3.0),
        Exercise(name="Neck Rolls", duration=60, instructions="Slowly roll head in circles to release tension.", category="General Fitness", difficulty="Beginner", calories_per_min=1.5),
        Exercise(name="Shoulder Shrugs", duration=60, instructions="Lift shoulders to ears and drop them.", category="General Fitness", difficulty="Beginner", calories_per_min=2.0),
        Exercise(name="Toe Touches", duration=60, instructions="Bend forward from hips and reach for toes.", category="General Fitness", difficulty="Beginner", calories_per_min=3.0),
        Exercise(name="Side-to-Side Hops", duration=60, instructions="Gentle hops from one foot to the other.", category="General Fitness", difficulty="Intermediate", calories_per_min=6.0),
        Exercise(name="Marches in Place", duration=60, instructions="Lift knees high while walking in one spot.", category="General Fitness", difficulty="Beginner", calories_per_min=4.0),
        Exercise(name="Wall Push-ups", duration=60, instructions="Stand facing wall, push away and back.", category="General Fitness", difficulty="Beginner", calories_per_min=3.5),
        Exercise(name="Seated Forward Fold", duration=60, instructions="Sit with legs straight, reach for feet.", category="General Fitness", difficulty="Beginner", calories_per_min=2.0),
        Exercise(name="Hip Circles", duration=60, instructions="Hands on hips, rotate hips in large circles.", category="General Fitness", difficulty="Beginner", calories_per_min=2.5),
        Exercise(name="Ankle Circles", duration=60, instructions="Rotate each ankle in both directions.", category="General Fitness", difficulty="Beginner", calories_per_min=1.5),
        Exercise(name="Wrist Rolls", duration=60, instructions="Clasp hands and rotate wrists.", category="General Fitness", difficulty="Beginner", calories_per_min=1.0),
        Exercise(name="Torso Twists", duration=60, instructions="Stand with feet apart, twist upper body side to side.", category="General Fitness", difficulty="Beginner", calories_per_min=3.5),
        Exercise(name="Knee to Chest Stretch", duration=60, instructions="Pull one knee to chest while lying or standing.", category="General Fitness", difficulty="Beginner", calories_per_min=2.5),
        Exercise(name="Butterfly Stretch", duration=60, instructions="Sit with soles of feet together, knees out to sides.", category="General Fitness", difficulty="Beginner", calories_per_min=2.0),
        Exercise(name="Cobra Stretch", duration=60, instructions="Lie face down, push upper body up with hands.", category="General Fitness", difficulty="Beginner", calories_per_min=2.5),
    ]
    
    try:
        # Always re-seed to pick up new columns and maintain a clean exercise list
        Exercise.query.delete()
        # Reset SQLite autoincrement sequence for clean IDs (1-63)
        try:
            db.session.execute(db.text("DELETE FROM sqlite_sequence WHERE name='exercise'"))
        except Exception:
            pass
        db.session.bulk_save_objects(exercises)
        db.session.commit()
        print("Database seeded successfully with 63 exercises.")
    except Exception as e:
        db.session.rollback()
        print(f"Warning: Database seeding failed: {e}. Session rolled back.")

# Prevent database initialization running twice during Werkzeug reload, which causes database locking issues.
if os.environ.get('WERKZEUG_RUN_MAIN') == 'true' or not app.debug:
    with app.app_context():
        db.create_all()
        seed_data()

# ─── Page Routes ───────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/workouts')
def workouts():
    return render_template('workouts.html')

@app.route('/progress')
def progress():
    return render_template('progress.html')

@app.route('/bmi')
def bmi():
    return render_template('bmi.html')

@app.route('/nutrition')
def nutrition():
    return render_template('nutrition.html')

@app.route('/plans')
def plans():
    return render_template('plans.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# ─── Exercise API ──────────────────────────────────────────
@app.route('/api/exercises/<category>')
def get_exercises(category):
    exercises = Exercise.query.filter_by(category=category).all()
    return jsonify([{
        'id': e.id,
        'name': e.name,
        'duration': e.duration,
        'instructions': e.instructions,
        'difficulty': e.difficulty,
        'calories_per_min': e.calories_per_min
    } for e in exercises])

# ─── History API ───────────────────────────────────────────
@app.route('/api/history', methods=['GET', 'POST'])
def handle_history():
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        new_entry = WorkoutHistory(
            exercise_name=data.get('name', 'Unknown'),
            duration_completed=data.get('duration', 0),
            category=data.get('category', 'General Fitness')
        )
        db.session.add(new_entry)
        db.session.commit()
        return jsonify({'status': 'success'})
    
    history = WorkoutHistory.query.order_by(WorkoutHistory.timestamp.desc()).all()
    return jsonify([{
        'exercise_name': h.exercise_name,
        'duration': h.duration_completed,
        'timestamp': h.timestamp.strftime("%Y-%m-%d %H:%M"),
        'category': h.category
    } for h in history])

# ─── Batch History API (Circuit Mode) ─────────────────────
@app.route('/api/history/batch', methods=['POST'])
def batch_history():
    data = request.get_json(silent=True) or {}
    entries = data.get('exercises', [])
    for ex in entries:
        new_entry = WorkoutHistory(
            exercise_name=ex.get('name', 'Unknown'),
            duration_completed=ex.get('duration', 0),
            category=ex.get('category', 'General Fitness')
        )
        db.session.add(new_entry)
    db.session.commit()
    return jsonify({'status': 'success', 'count': len(entries)})

@app.route('/api/history/list')
def get_history_list():
    history = WorkoutHistory.query.order_by(WorkoutHistory.timestamp.desc()).all()
    return jsonify([{
        'exercise_name': h.exercise_name,
        'duration': h.duration_completed,
        'timestamp': h.timestamp.strftime("%Y-%m-%d %H:%M"),
        'category': h.category
    } for h in history])

@app.route('/api/history/clear', methods=['POST'])
def clear_history():
    WorkoutHistory.query.delete()
    # Reset SQLite autoincrement sequence for clean history IDs
    try:
        db.session.execute(db.text("DELETE FROM sqlite_sequence WHERE name='workout_history'"))
    except Exception:
        pass
    db.session.commit()
    return jsonify({'status': 'cleared'})

# ─── Stats API ─────────────────────────────────────────────
@app.route('/api/stats')
def get_stats():
    total_workouts = WorkoutHistory.query.count()
    total_time = db.session.query(func.sum(WorkoutHistory.duration_completed)).scalar() or 0
    
    # Category breakdown
    categories = db.session.query(
        WorkoutHistory.category,
        func.count(WorkoutHistory.id)
    ).group_by(WorkoutHistory.category).all()
    category_breakdown = {cat: count for cat, count in categories}
    
    # Favorite category
    favorite = max(category_breakdown, key=category_breakdown.get) if category_breakdown else "None yet"
    
    # Streak calculation (consecutive days with workouts)
    dates = db.session.query(
        func.date(WorkoutHistory.timestamp)
    ).distinct().order_by(func.date(WorkoutHistory.timestamp).desc()).all()
    
    streak = 0
    if dates:
        today = datetime.now(timezone.utc).date()
        prev = today
        for (d,) in dates:
            if isinstance(d, str):
                d = datetime.strptime(d, "%Y-%m-%d").date()
            diff = (prev - d).days
            if diff <= 1:
                streak += 1
                prev = d
            else:
                break
    
    # Weekly data (last 7 days)
    week_ago = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=7)
    weekly = db.session.query(
        func.date(WorkoutHistory.timestamp),
        func.count(WorkoutHistory.id)
    ).filter(WorkoutHistory.timestamp >= week_ago).group_by(
        func.date(WorkoutHistory.timestamp)
    ).all()
    
    weekly_data = {}
    for i in range(7):
        day = (datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=6-i)).strftime("%Y-%m-%d")
        weekly_data[day] = 0
    for date_str, count in weekly:
        if isinstance(date_str, str):
            weekly_data[date_str] = count
        else:
            weekly_data[date_str.strftime("%Y-%m-%d")] = count

    return jsonify({
        'total_workouts': total_workouts,
        'total_time': total_time,
        'streak': streak,
        'favorite_category': favorite,
        'category_breakdown': category_breakdown,
        'weekly_data': weekly_data
    })

# ─── Contact API ───────────────────────────────────────────
@app.route('/api/contact', methods=['POST'])
def submit_contact():
    data = request.get_json(silent=True) or {}
    msg = ContactMessage(
        name=data.get('name', ''),
        email=data.get('email', ''),
        subject=data.get('subject', ''),
        message=data.get('message', '')
    )
    db.session.add(msg)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Thank you! We will get back to you soon.'})

if __name__ == '__main__':
    app.run(debug=True)
