from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory, render_template_string
import os
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
app.secret_key = "super_secret_lms_key"

# --- ఫోల్డర్ సెటప్ ---
UPLOAD_FOLDER = 'uploads/courses'
CERTIFICATE_FOLDER = 'uploads/certificates'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CERTIFICATE_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['CERTIFICATE_FOLDER'] = CERTIFICATE_FOLDER

# --- 1. యూజర్ల డేటాబేస్ (నీ డాక్యుమెంట్ లోని అన్ని కేటగిరీలతో) ---
users = [
    {"id": 1, "username": "admin", "password": "123", "role": "Admin", "department": "ALL"},
    {"id": 2, "username": "subadmin", "password": "123", "role": "Sub Admin", "department": "ALL"},
    {"id": 3, "username": "manager1", "password": "123", "role": "Manager", "department": "IT"},
    {"id": 4, "username": "stl1", "password": "123", "role": "STL", "department": "IT"},
    {"id": 5, "username": "tl1", "password": "123", "role": "TL", "department": "IT"},
    {"id": 6, "username": "employee", "password": "123", "role": "Employee", "department": "Medical"}
]

courses = []
reports = []
certificates = []

# గ్లోబల్ చాట్ & అలర్ట్స్ కోసం డెమో డేటా
notifications = [
    {"id": 1, "sender": "Admin", "recipient": "All", "message": "Welcome everyone to the new LMS Portal! Please check your assigned courses.", "timestamp": "10 mins ago"},
    {"id": 2, "sender": "Trainer", "recipient": "All", "message": "Tomorrow's Workplace Safety training session is rescheduled to 10 AM.", "timestamp": "1 hour ago"}
] 

# --- 2. రోల్ బేస్డ్ పర్మిషన్స్ మ్యాట్రిక్స్ ---
role_permissions = {
    "Admin": ["upload_course", "upload_certificate", "register_staff", "send_notification", "manage_users", "manage_permissions"],
    "Sub Admin": ["upload_course", "upload_certificate", "register_staff", "send_notification"],
    "Manager": ["upload_course", "upload_certificate", "send_notification"],
    "STL": ["upload_course", "send_notification"],
    "TL": ["upload_course", "send_notification"],
    "Employee": []
}

# --- 3. హోమ్ / డైనమిక్ లాగిన్ పేజీ ---
@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>LMS Login</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { background: #f1f5f9; font-family: 'Segoe UI', sans-serif; }
            .login-card { width: 400px; border: none; border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,0.05); }
        </style>
    </head>
    <body class="d-flex justify-content-center align-items-center vh-100">
        <div class="card p-5 login-card text-center bg-white">
            <h3 class="fw-bold mb-2 text-primary">LMS Portal</h3>
            <p class="text-muted small mb-4">Enter your credentials to login</p>
            
            {% with messages = get_flashed_messages(with_categories=true) %}
              {% if messages %}
                {% for category, message in messages %}
                  <div class="alert alert-{{ category }} py-2 small text-start" role="alert">
                    {{ message }}
                  </div>
                {% endfor %}
              {% endif %}
            {% endwith %}
            
            <form action="/login" method="POST">
                <div class="mb-3 text-start">
                    <label class="form-label small fw-bold">Username</label>
                    <input type="text" class="form-control" name="username" placeholder="Username" required>
                </div>
                <div class="mb-4 text-start">
                    <label class="form-label small fw-bold">Password</label>
                    <input type="password" class="form-control" name="password" placeholder="Password" required>
                </div>
                <button type="submit" class="btn btn-primary w-100 fw-bold py-2 shadow-sm">
                    Sign In
                </button>
            </form>
        </div>
    </body>
    </html>
    ''')

# --- 4. లాగిన్ వెరిఫికేషన్ ---
@app.route('/login', methods=['POST'])
def login():
    input_username = request.form.get('username')
    input_password = request.form.get('password')
    
    user = next((u for u in users if u['username'] == input_username and u['password'] == input_password), None)
    
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        session['department'] = user['department']
        flash(f"Welcome back, {user['username']}!", "success")
        return redirect(url_for('dashboard'))
    else:
        flash("తప్పుడు Username లేదా Password! మళ్ళీ ప్రయత్నించండి.", "danger")
        return redirect(url_for('index'))

# --- 5. మెయిన్ డాష్‌బోర్డ్ రౌట్ ---
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('index'))
    
    # గ్లోబల్ లేదా పర్సనల్ మెసేజ్‌లు ఫిల్టర్ చేయడం
    my_notifications = [n for n in notifications if n['recipient'] == session['username'] or n['recipient'] == 'All']
    
    return render_template('dashboard.html', 
                           courses=courses, 
                           users=users, 
                           reports=reports,
                           certificates=certificates,
                           notifications=my_notifications,
                           role_permissions=role_permissions)

# --- 6. కోర్స్ అప్‌లోడ్ ---
@app.route('/upload_course', methods=['POST'])
def upload_course():
    allowed_roles = ['Admin', 'Sub Admin', 'Manager', 'STL', 'TL']
    if 'role' in session and session['role'] in allowed_roles:
        title = request.form.get('title')
        department = request.form.get('department')
        description = request.form.get('description')
        quiz_url = request.form.get('quiz_url', '#')
        
        video_file = request.files.get('video_file')
        pdf_file = request.files.get('pdf_file')
        
        video_filename = ""
        pdf_filename = ""
        
        if video_file and video_file.filename != '':
            video_filename = secure_filename(video_file.filename)
            video_file.save(os.path.join(app.config['UPLOAD_FOLDER'], video_filename))
            
        if pdf_file and pdf_file.filename != '':
            pdf_filename = secure_filename(pdf_file.filename)
            pdf_file.save(os.path.join(app.config['UPLOAD_FOLDER'], pdf_filename))
            
        new_course = {
            "id": len(courses) + 1,
            "title": title,
            "department": department,
            "description": description,
            "video_file": video_filename,
            "pdf_file": pdf_filename,
            "quiz_url": quiz_url
        }
        courses.append(new_course)
        
        reports.append({
            "username": session['username'],
            "department": session['department'],
            "action": f"Uploaded course: {title}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
        })
        
        flash("Course uploaded successfully!", "success")
    else:
        flash("మీకు కోర్సులు అప్‌లోడ్ చేసే అనుమతి లేదు!", "danger")
    return redirect(url_for('dashboard'))

# --- 7. కొత్త స్టాఫ్ / ఎంప్లాయ్ రిజిస్ట్రేషన్ (ఫిక్స్డ్) ---
@app.route('/register_staff', methods=['POST'])
def register_staff():
    # Admin మరియు Sub Admin లు మాత్రమే కొత్త వాళ్ళని యాడ్ చేయగలరు
    if 'role' in session and session['role'] in ['Admin', 'Sub Admin']:
        role = request.form.get('role')
        username = request.form.get('username')
        password = request.form.get('password')
        department = request.form.get('department')
        
        # యూజర్ పేరు ముందే ఉందో లేదో చెక్ చేయడం
        if any(u['username'] == username for u in users):
            flash("ఈ Username ముందే ఉనికిలో ఉంది!", "danger")
            return redirect(url_for('dashboard'))

        new_user = {
            "id": len(users) + 1,
            "username": username,
            "password": password,
            "role": role,
            "department": department
        }
        users.append(new_user)
        flash(f"New {role} '{username}' registered successfully!", "success")
    else:
        flash("మీకు కొత్త స్టాఫ్‌ను రిజిస్టర్ చేసే హక్కు లేదు!", "danger")
    return redirect(url_for('dashboard'))

# --- 8. గ్లోబల్ చాట్ / నోటిఫికేషన్ పంపడం (ఫిక్స్డ్) ---
@app.route('/send_notification', methods=['POST'])
def send_notification():
    if 'username' in session:
        sender = session['username']
        recipient = request.form.get('recipient', 'All') # Default గా అందరికీ వెళ్తుంది
        message = request.form.get('message')
        
        if not message:
            flash("సందేశం ఖాళీగా ఉండకూడదు!", "warning")
            return redirect(url_for('dashboard'))

        new_notification = {
            "id": len(notifications) + 1,
            "sender": sender,
            "recipient": recipient,
            "message": message,
            "timestamp": "Just now"
        }
        notifications.insert(0, new_notification) # కొత్త మెసేజ్ లు పైకి రావడానికి insert వాడాను
        
        flash("Message sent successfully!", "success")
    return redirect(url_for('dashboard'))

# --- 9. పర్మిషన్స్ మేనేజ్‌మెంట్ రౌట్స్ ---
@app.route('/permissions')
def permissions():
    if 'role' not in session or session['role'] != 'Admin':
        flash("ఈ పేజీని చూసే హక్కు మీకు లేదు!", "danger")
        return redirect(url_for('dashboard'))
    return render_template('permissions.html', role_permissions=role_permissions)

@app.route('/save_permissions', methods=['POST'])
def save_permissions():
    if 'role' not in session or session['role'] != 'Admin':
        flash("మీకు పర్మిషన్స్ మార్చే హక్కు లేదు!", "danger")
        return redirect(url_for('dashboard'))
        
    for role in role_permissions.keys():
        selected_perms = request.form.getlist(f'perms_{role}')
        role_permissions[role] = selected_perms
        
    flash("Permissions successfully updated!", "success")
    return redirect(url_for('permissions'))

# --- 10. యూజర్ డిలీట్ ---
@app.route('/delete_user/<int:user_id>')
def delete_user(user_id):
    global users
    if 'role' in session and session['role'] == 'Admin':
        users = [u for u in users if u['id'] != user_id]
        flash("User deleted successfully!", "danger")
    return redirect(url_for('dashboard'))

# --- 11. ఫైల్స్ డౌన్‌లోడ్/వ్యూ ---
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# --- 12. లాగౌట్ ---
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been successfully logged out.", "info")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)