from flask import Flask, render_template_string, request, redirect
import requests
import json

app = Flask(__name__)

# --- Configuration ---
API_BASE = "https://api.mystudyhub.shop/RWA"
# Main App Logo
APP_LOGO = "https://i.ibb.co/sd4yt3bt/download.jpg"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'application/json'
}

# --- Backend Security / Config ---
# We serve this from Python to the Frontend to keep HTML cleaner
FIREBASE_CONFIG = {
    "apiKey": "AIzaSyDSg8cq4UIt8V_EbIDsBKHx3s5xScDv5gg",
    "authDomain": "nt-eduhelperofficial.firebaseapp.com",
    "projectId": "nt-eduhelperofficial",
    "storageBucket": "nt-eduhelperofficial.firebasestorage.app",
    "messagingSenderId": "308024788157",
    "appId": "1:308024788157:web:55b13814f6aaf5ce04e3d4",
    "measurementId": "G-GN86H7HR2B"
}

# --- HTML TEMPLATE ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rojgar With Ankit | Student Portal</title>
    
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">

    <script src="https://www.gstatic.com/firebasejs/9.6.1/firebase-app-compat.js"></script>
    <script src="https://www.gstatic.com/firebasejs/9.6.1/firebase-auth-compat.js"></script>

    <style>
        :root {
            --primary: #d32f2f; /* RWA Red */
            --primary-dark: #b71c1c;
            --accent: #1a73e8;
            --bg-color: #f0f2f5;
            --glass: rgba(255, 255, 255, 0.95);
            --shadow-sm: 0 2px 8px rgba(0,0,0,0.1);
            --shadow-lg: 0 10px 25px rgba(0,0,0,0.15);
        }

        * { box-sizing: border-box; }

        body {
            margin: 0;
            font-family: 'Poppins', sans-serif;
            background-color: var(--bg-color);
            color: #333;
            overflow-x: hidden;
            padding-bottom: 60px;
        }

        /* --- KEYFRAME ANIMATIONS --- */
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        @keyframes slideUp { from { transform: translateY(30px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
        @keyframes pulse { 0% { transform: scale(1); } 50% { transform: scale(1.05); } 100% { transform: scale(1); } }
        @keyframes float { 0% { transform: translateY(0px); } 50% { transform: translateY(-10px); } 100% { transform: translateY(0px); } }
        @keyframes glow { 0% { box-shadow: 0 0 5px rgba(211, 47, 47, 0.2); } 50% { box-shadow: 0 0 20px rgba(211, 47, 47, 0.6); } 100% { box-shadow: 0 0 5px rgba(211, 47, 47, 0.2); } }

        /* --- AUTH OVERLAY --- */
        #auth-overlay {
            position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(255,255,255,0.98);
            z-index: 9999;
            display: flex; flex-direction: column; justify-content: center; align-items: center;
            transition: opacity 0.5s;
        }
        .login-card {
            background: white; padding: 40px; border-radius: 20px;
            box-shadow: var(--shadow-lg); text-align: center;
            animation: slideUp 0.6s cubic-bezier(0.16, 1, 0.3, 1);
            max-width: 90%; width: 380px;
            border: 1px solid rgba(0,0,0,0.05);
        }
        .login-logo {
            width: 100px; height: 100px; border-radius: 50%;
            object-fit: cover; margin-bottom: 20px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            animation: pulse 3s infinite ease-in-out;
        }
        .login-btn {
            background: white; color: #444; border: 1px solid #ddd;
            padding: 12px 25px; border-radius: 50px; cursor: pointer;
            font-weight: 600; display: flex; align-items: center; justify-content: center;
            gap: 12px; margin-top: 25px; transition: 0.3s; width: 100%;
            box-shadow: var(--shadow-sm);
        }
        .login-btn:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(0,0,0,0.1); }

        /* --- HEADER --- */
        .navbar {
            background: white; height: 70px; display: flex; align-items: center; justify-content: space-between;
            padding: 0 5%; position: sticky; top: 0; z-index: 1000;
            box-shadow: 0 4px 20px -10px rgba(0,0,0,0.1);
            backdrop-filter: blur(10px); background: rgba(255,255,255,0.9);
        }
        .nav-brand { display: flex; align-items: center; gap: 12px; text-decoration: none; color: inherit; }
        .nav-logo { width: 45px; height: 45px; border-radius: 50%; object-fit: cover; border: 2px solid var(--primary); }
        .nav-title { font-weight: 700; font-size: 1.2rem; color: var(--primary); letter-spacing: -0.5px; }
        
        .user-profile { position: relative; cursor: pointer; }
        .user-avatar { width: 40px; height: 40px; border-radius: 50%; border: 2px solid #eee; transition: 0.3s; }
        .user-avatar:hover { border-color: var(--primary); transform: scale(1.1); }

        /* --- MAIN CONTENT --- */
        .container { max-width: 1200px; margin: 30px auto; padding: 0 20px; display: none; /* Hidden till login */ }
        
        .section-header { 
            display: flex; justify-content: space-between; align-items: center; margin-bottom: 30px; 
            animation: fadeIn 0.8s ease;
        }
        .back-btn { 
            background: white; padding: 8px 20px; border-radius: 30px; 
            text-decoration: none; color: #555; font-weight: 600; 
            box-shadow: var(--shadow-sm); transition: 0.3s; display: inline-flex; align-items: center; gap: 8px;
        }
        .back-btn:hover { transform: translateX(-5px); color: var(--primary); }

        /* --- GRID --- */
        .grid { 
            display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 25px; 
            perspective: 1000px;
        }
        .card {
            background: white; border-radius: 16px; overflow: hidden;
            box-shadow: var(--shadow-sm); transition: 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            text-decoration: none; color: inherit; position: relative;
            animation: slideUp 0.6s ease-out backwards;
        }
        /* Staggered Animation Logic handled in CSS mostly via nth-child */
        .card:nth-child(1) { animation-delay: 0.1s; }
        .card:nth-child(2) { animation-delay: 0.2s; }
        .card:nth-child(3) { animation-delay: 0.3s; }
        .card:nth-child(4) { animation-delay: 0.4s; }
        
        .card:hover { transform: translateY(-10px) scale(1.02); box-shadow: var(--shadow-lg); }
        
        .card-img { width: 100%; height: 160px; object-fit: cover; background: #f0f0f0; }
        .card-content { padding: 20px; }
        .card-title { font-weight: 700; font-size: 1.05rem; margin-bottom: 8px; line-height: 1.4; }
        .card-meta { color: #666; font-size: 0.9rem; display: block; margin-bottom: 15px; }
        .card-action { 
            background: #fff0f0; color: var(--primary); text-align: center; padding: 10px; 
            border-radius: 8px; font-weight: 600; font-size: 0.9rem; transition: 0.3s;
        }
        .card:hover .card-action { background: var(--primary); color: white; }

        /* --- VIDEO LIST --- */
        .video-item { 
            display: flex; gap: 15px; background: white; padding: 15px; border-radius: 12px;
            margin-bottom: 15px; box-shadow: var(--shadow-sm); transition: 0.3s;
            animation: slideUp 0.5s ease backwards; align-items: center;
        }
        .video-item:hover { transform: translateX(5px); box-shadow: var(--shadow-lg); }
        .vid-thumb { width: 120px; height: 70px; border-radius: 8px; object-fit: cover; flex-shrink: 0; }
        .vid-info { flex: 1; }
        .vid-title { font-weight: 600; font-size: 0.95rem; margin-bottom: 5px; }
        .vid-btn { 
            display: inline-block; background: var(--primary); color: white; 
            padding: 5px 15px; border-radius: 4px; text-decoration: none; font-size: 0.8rem;
        }

        /* =========================================
           ABOUT DEVELOPER SECTION (Responsive & Animated)
           ========================================= */
        .about-section {
            margin-top: 60px;
            padding: 60px 20px;
            background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
            border-radius: 30px;
            box-shadow: inset 0 0 20px rgba(0,0,0,0.02);
            position: relative;
            overflow: hidden;
            animation: fadeIn 1s ease-in-out;
        }
        
        .section-title {
            text-align: center; font-size: 2rem; color: #2d3436; margin-bottom: 40px;
            position: relative; display: inline-block; left: 50%; transform: translateX(-50%);
        }
        .section-title::after {
            content: ''; position: absolute; bottom: -10px; left: 0; width: 100%; height: 4px;
            background: var(--primary); border-radius: 2px;
        }

        .about-content {
            display: flex; flex-wrap: wrap; justify-content: center; gap: 50px; align-items: center;
        }

        /* Image Side */
        .about-image-wrapper { position: relative; }
        .about-image {
            width: 280px; height: 280px; position: relative; z-index: 2;
            animation: float 6s ease-in-out infinite;
        }
        .about-image img {
            width: 100%; height: 100%; border-radius: 50%; object-fit: cover;
            border: 8px solid white; box-shadow: 0 20px 40px rgba(0,0,0,0.15);
        }
        .about-badge {
            position: absolute; bottom: 20px; right: 0px; background: white;
            padding: 10px 20px; border-radius: 30px; box-shadow: 0 10px 20px rgba(0,0,0,0.1);
            display: flex; align-items: center; gap: 10px; font-weight: bold; color: var(--primary);
            animation: pulse 3s infinite;
        }

        /* Info Side */
        .about-info { max-width: 600px; }
        .about-info h3 { font-size: 2rem; margin: 0 0 10px 0; color: #2d3436; }
        .aka { color: var(--primary); font-size: 1.2rem; font-weight: 500; }
        .intro-text { font-style: italic; color: #636e72; font-size: 1.1rem; border-left: 4px solid var(--primary); padding-left: 15px; }
        .work-style { background: #e3f2fd; color: #1565c0; display: inline-block; padding: 5px 15px; border-radius: 20px; font-size: 0.9rem; font-weight: 600; margin-bottom: 25px; }

        /* Details Grid */
        .about-details { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .detail-item { display: flex; align-items: center; gap: 15px; background: white; padding: 15px; border-radius: 12px; box-shadow: 0 5px 15px rgba(0,0,0,0.05); transition: 0.3s; }
        .detail-item:hover { transform: translateY(-5px); box-shadow: 0 10px 20px rgba(0,0,0,0.1); }
        .detail-icon { width: 40px; height: 40px; background: #ffebee; color: var(--primary); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.2rem; }
        .detail-content { display: flex; flex-direction: column; font-size: 0.9rem; }
        
        /* Skills */
        .skills-grid { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 15px; }
        .skill-tag {
            background: white; padding: 8px 16px; border-radius: 20px; font-size: 0.9rem; font-weight: 500;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05); border: 1px solid #eee; display: flex; align-items: center; gap: 8px;
            animation: slideUp 0.5s ease-out backwards;
            transition: 0.3s;
        }
        .skill-tag:hover { background: var(--primary); color: white; transform: translateY(-3px); }
        
        .glowing-divider { height: 2px; background: linear-gradient(90deg, transparent, var(--primary), transparent); margin-top: 50px; opacity: 0.5; animation: glow 3s infinite; }

        /* Responsive Fixes */
        @media (max-width: 768px) {
            .about-content { flex-direction: column; text-align: center; }
            .about-image { width: 220px; height: 220px; margin: 0 auto; }
            .about-details { text-align: left; }
            .section-title { font-size: 1.8rem; }
            .about-info h3 { font-size: 1.6rem; }
            .intro-text { text-align: center; border: none; font-size: 1rem; }
            .skills-grid { justify-content: center; }
        }

        /* --- PLAYER MODE --- */
        .player-wrapper { background: black; height: 100vh; width: 100%; display: flex; flex-direction: column; }
        iframe { width: 100%; flex: 1; border: none; }
        .player-header { padding: 15px; background: #111; color: white; display: flex; align-items: center; gap: 20px; }
        .player-back { color: white; text-decoration: none; font-size: 1.2rem; }

    </style>
</head>
<body>

<div id="auth-overlay">
    <div class="login-card">
        <img src="{{ logo }}" class="login-logo" alt="Logo">
        <h2 style="margin:0;">Student Portal</h2>
        <p style="color:#666; margin-bottom:30px;">Access your batches safely.</p>
        <button class="login-btn" onclick="googleLogin()">
            <img src="https://www.gstatic.com/firebasejs/ui/2.0.0/images/auth/google.svg" width="20">
            Sign in with Google
        </button>
        <p style="font-size:0.8rem; color:#aaa; margin-top:20px;">Secured by Firebase</p>
    </div>
</div>

{% if player_mode %}
    <div class="player-wrapper">
        <div class="player-header">
            <a href="javascript:history.back()" class="player-back"><i class="fas fa-arrow-left"></i></a>
            <span>Now Playing...</span>
        </div>
        <iframe src="{{ stream_url }}" allowfullscreen allow="autoplay; encrypted-media"></iframe>
    </div>

{% else %}
    <nav class="navbar">
        <a href="/" class="nav-brand">
            <img src="{{ logo }}" class="nav-logo" alt="Logo">
            <span class="nav-title">RWA Portal</span>
        </a>
        <div class="user-profile" onclick="logout()" title="Logout">
            <img id="user-img" src="" class="user-avatar" style="display:none;">
            <i class="fas fa-user-circle fa-2x" id="default-user" style="color:#ccc;"></i>
        </div>
    </nav>

    <div class="container" id="main-content">
        
        <div class="section-header">
            {% if back_url %}
                <a href="{{ back_url }}" class="back-btn"><i class="fas fa-arrow-left"></i> Back</a>
            {% else %}
                <h2 style="margin:0;">Your Batches</h2>
            {% endif %}
        </div>

        <div class="grid">
            {% if items %}
                {% for item in items %}
                <a href="{{ item.link }}" class="card">
                    <img src="{{ item.image }}" class="card-img" loading="lazy" onerror="this.src='{{ logo }}'">
                    <div class="card-content">
                        <div class="card-title">{{ item.title }}</div>
                        {% if item.subtitle %}
                        <small class="card-meta">{{ item.subtitle }}</small>
                        {% endif %}
                        <div class="card-action">Open Now</div>
                    </div>
                </a>
                {% endfor %}
            {% endif %}
        </div>

        {% if contents %}
            <div style="background:white; border-radius:15px; padding:20px; box-shadow:var(--shadow-sm);">
                {% for c in contents %}
                <div class="video-item">
                    <img src="{{ c.thumbnail }}" class="vid-thumb" onerror="this.src='{{ logo }}'">
                    <div class="vid-info">
                        <div class="vid-title">{{ c.title }}</div>
                        <small style="color:#666; display:block; margin-bottom:5px;">{{ c.type }}</small>
                    </div>
                    <a href="/play?courseid={{ c.batch_id }}&videoid={{ c.id }}&type={{ c.type }}&url={{ c.raw_link | urlencode }}" class="vid-btn">
                        <i class="fas fa-play"></i> Play
                    </a>
                </div>
                {% endfor %}
            </div>
        {% endif %}

        {% if not items and not contents %}
            <div style="text-align:center; padding:50px; color:#999;">Loading or No Content...</div>
        {% endif %}


        <section id="about" class="about-section">
            <div class="section-title">About Developer</div>
            <div class="about-content">
                <div class="about-image-wrapper">
                    <div class="about-image">
                        <img src="https://i.ibb.co/Y4DsKLBB/Gemini-Generated-Image-ww20n7ww20n7ww20.png" alt="MadXAbhi">
                        <div class="about-badge">
                            <i class="fas fa-code"></i>
                            <span>UntoldPlays</span>
                        </div>
                    </div>
                </div>
                <div class="about-info">
                    <h3>Hey there! I'm Shreyash Singh <br><span class="aka">(UntoldPlays)</span></h3>
                    <p class="intro-text">"Dream Big, Hustle Hard, and Never Stop Exploring!"</p>
                    <p class="work-style"><i class="fas fa-user-check"></i> Solo Developer - All projects built independently</p>
                    
                    <div class="about-details">
                        <div class="detail-item">
                            <div class="detail-icon"><i class="fas fa-graduation-cap"></i></div>
                            <div class="detail-content">
                                <span><strong>Education</strong></span>
                                <span>Class 10th | Batch: 2025-26</span>
                            </div>
                        </div>
                        <div class="detail-item">
                            <div class="detail-icon"><i class="fas fa-map-marker-alt"></i></div>
                            <div class="detail-content">
                                <span><strong>Location</strong></span>
                                <span>UP, India</span>
                            </div>
                        </div>
                        <div class="detail-item">
                            <div class="detail-icon"><i class="fas fa-birthday-cake"></i></div>
                            <div class="detail-content">
                                <span><strong>Birthday</strong></span>
                                <span id="dynamic-age">28 August | Age: --</span>
                            </div>
                        </div>
                        <div class="detail-item">
                            <div class="detail-icon"><i class="fas fa-rocket"></i></div>
                            <div class="detail-content">
                                <span><strong>Founder</strong></span>
                                <span>EduXStream</span>
                            </div>
                        </div>
                    </div>

                    <div class="skills-section">
                        <h4><i class="fas fa-tools"></i> Skills & Technologies</h4>
                        <div class="skills-grid">
                            <span class="skill-tag" style="animation-delay: 0.1s;"><i class="fab fa-python"></i> Python</span>
                            <span class="skill-tag" style="animation-delay: 0.2s;"><i class="fab fa-java"></i> Java</span>
                            <span class="skill-tag" style="animation-delay: 0.3s;"><i class="fab fa-js"></i> JavaScript</span>
                            <span class="skill-tag" style="animation-delay: 0.4s;"><i class="fab fa-html5"></i> HTML</span>
                            <span class="skill-tag" style="animation-delay: 0.5s;"><i class="fab fa-css3-alt"></i> CSS</span>
                            <span class="skill-tag" style="animation-delay: 0.6s;"><i class="fas fa-shield-alt"></i> Frida</span>
                            <span class="skill-tag" style="animation-delay: 0.7s;"><i class="fas fa-mobile-alt"></i> App Dev</span>
                            <span class="skill-tag" style="animation-delay: 0.8s;"><i class="fas fa-palette"></i> UI/UX</span>
                            <span class="skill-tag" style="animation-delay: 0.9s;"><i class="fab fa-github"></i> Git & GitHub</span>
                            <span class="skill-tag" style="animation-delay: 1.0s;"><i class="fas fa-cloud"></i> REST APIs</span>
                            <span class="skill-tag" style="animation-delay: 1.1s;"><i class="fab fa-telegram"></i> Telegram Bots</span>
                            <span class="skill-tag" style="animation-delay: 1.2s;"><i class="fas fa-spider"></i> Web Scraping</span>
                            <span class="skill-tag" style="animation-delay: 1.3s;"><i class="fas fa-brain"></i> Aur chize bhool gaya...</span>
                        </div>
                    </div>
                </div>
            </div>
            <div class="glowing-divider"></div>
        </section>

    </div>
{% endif %}

<script>
    // --- BACKEND PROVIDED CONFIG ---
    // Injected securely via Python Jinja2
    const firebaseConfig = {{ firebase_config | tojson }};

    // Initialize Firebase
    if (!firebase.apps.length) {
        firebase.initializeApp(firebaseConfig);
    }
    const auth = firebase.auth();
    const provider = new firebase.auth.GoogleAuthProvider();

    const overlay = document.getElementById('auth-overlay');
    const mainContent = document.getElementById('main-content');
    const userImg = document.getElementById('user-img');
    const defaultUser = document.getElementById('default-user');

    // --- AUTH LISTENER ---
    auth.onAuthStateChanged((user) => {
        if (user) {
            console.log("Secure Session Active");
            if(overlay) { 
                overlay.style.opacity = '0';
                setTimeout(() => overlay.style.display = 'none', 500);
            }
            if(mainContent) mainContent.style.display = 'block';
            
            if(userImg) {
                userImg.src = user.photoURL;
                userImg.style.display = 'block';
                defaultUser.style.display = 'none';
            }
        } else {
            if(overlay) {
                overlay.style.display = 'flex';
                setTimeout(() => overlay.style.opacity = '1', 10);
            }
            if(mainContent) mainContent.style.display = 'none';
        }
    });

    function googleLogin() {
        auth.signInWithPopup(provider).catch((error) => {
            alert("Login Error: " + error.message);
        });
    }

    function logout() {
        if(confirm("Logout from Student Portal?")) {
            auth.signOut();
            location.reload();
        }
    }

    // --- DYNAMIC AGE CALCULATOR ---
    // Automatically updates your age every year
    document.addEventListener("DOMContentLoaded", function() {
        const birthDate = new Date("2008-08-28"); // Assumed year based on Class 10th
        const today = new Date();
        let age = today.getFullYear() - birthDate.getFullYear();
        const m = today.getMonth() - birthDate.getMonth();
        if (m < 0 || (m === 0 && today.getDate() < birthDate.getDate())) {
            age--;
        }
        // Update text if element exists
        const ageEl = document.getElementById('dynamic-age');
        if(ageEl) ageEl.innerHTML = `28 August | Age: ${age}`;
    });
</script>
</body>
</html>
"""

# --- HELPERS ---
def get_api(url):
    try:
        r = requests.get(url, headers=HEADERS)
        r.raise_for_status()
        return r.json()
    except: return None

# --- ROUTES ---

@app.route('/')
def index(): return redirect('/batches')

@app.route('/batches')
def batches():
    data = get_api(f"{API_BASE}/batches")
    items = []
    if data and 'data' in data:
        for b in data['data']:
            items.append({
                'title': b.get('course_name'), 
                'subtitle': f"Price: {b.get('price')}",
                'image': b.get('course_thumbnail'), 
                'link': f"/subjects/{b.get('id')}"
            })
    return render_template_string(HTML_TEMPLATE, items=items, player_mode=False, logo=APP_LOGO, firebase_config=FIREBASE_CONFIG)

@app.route('/subjects/<batch_id>')
def subjects(batch_id):
    data = get_api(f"{API_BASE}/subjects/{batch_id}")
    items = []
    if data and 'data' in data:
        for s in data['data']:
            sid = s.get('subjectid')
            items.append({
                'title': s.get('subject_name'), 
                'subtitle': f"ID: {sid}",
                'image': s.get('subject_logo'), 
                'link': f"/topics/{batch_id}/{sid}"
            })
    return render_template_string(HTML_TEMPLATE, items=items, back_url="/batches", player_mode=False, logo=APP_LOGO, firebase_config=FIREBASE_CONFIG)

@app.route('/topics/<batch_id>/<subject_id>')
def topics(batch_id, subject_id):
    data = get_api(f"{API_BASE}/batches/{batch_id}/topics/{subject_id}")
    items = []
    if data and 'data' in data:
        for t in data['data']:
            tid = t.get('topicid')
            items.append({
                'title': t.get('topic_name'), 
                'subtitle': f"ID: {tid}",
                'image': t.get('topic_logo'), 
                'link': f"/contents/{batch_id}/{subject_id}/{tid}"
            })
    return render_template_string(HTML_TEMPLATE, items=items, back_url=f"/subjects/{batch_id}", player_mode=False, logo=APP_LOGO, firebase_config=FIREBASE_CONFIG)

@app.route('/contents/<batch_id>/<subject_id>/<topic_id>')
def contents(batch_id, subject_id, topic_id):
    data = get_api(f"{API_BASE}/batches/{batch_id}/subjects/{subject_id}/topics/{topic_id}/contents")
    content_list = []
    if data and 'data' in data:
        for c in data['data']:
            video_id = c.get('id')
            thumb = c.get('thumbnail', '')
            ctype = c.get('material_type', 'FILE')
            title = c.get('Title', 'Untitled')
            raw_link = c.get('pdf_link2') or c.get('video_url') or c.get('url') or c.get('pdf_link') or ""

            content_list.append({
                'title': title, 
                'type': ctype, 
                'thumbnail': thumb,
                'id': video_id,
                'batch_id': batch_id,
                'raw_link': raw_link
            })
            
    return render_template_string(HTML_TEMPLATE, contents=content_list, back_url=f"/topics/{batch_id}/{subject_id}", player_mode=False, logo=APP_LOGO, firebase_config=FIREBASE_CONFIG)

@app.route('/play')
def play():
    course_id = request.args.get('courseid') 
    video_id = request.args.get('videoid')   
    ctype = request.args.get('type', 'FILE')
    raw_url = request.args.get('url', '')

    if 'pdf' in ctype.lower() or (raw_url and raw_url.endswith('.pdf')):
         return redirect(f"https://pdfweb.classx.co.in/pdfjs/web/viewer-new.html?file={raw_url}")

    embed_url = f"https://www.mystudyhub.shop/watch?app=RWA&courseid={course_id}&videoid={video_id}"

    return render_template_string(HTML_TEMPLATE, player_mode=True, stream_url=embed_url, logo=APP_LOGO, firebase_config=FIREBASE_CONFIG)

if __name__ == '__main__':
    app.run(debug=True)
