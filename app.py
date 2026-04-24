import streamlit as st
import requests
from datetime import date

# ---------- CONFIG ----------
BACKEND_URL = "http://127.0.0.1:8000"
DUMMY_IMAGE_URL = "https://images.unsplash.com/photo-1462331940025-496dfbfc7564?auto=format&fit=crop&w=1000&q=80"

st.set_page_config(page_title="Vecna Day", layout="wide")

# ---------- CSS ----------
st.markdown("""
<style>

/* BACKGROUND */
html, body, [data-testid="stAppViewContainer"] {
    background: radial-gradient(circle at 50% 50%, #0b1026 0%, #010206 100%);
    color: white;
    overflow-x: hidden;
}

/* --- STATIC NIGHT SKY (MILKY WAY EFFECT) --- */
.static-stars {
    position: fixed;
    top: 0; left: 0; width: 100vw; height: 100vh;
    background-image: 
        radial-gradient(1px 1px at 20px 30px, #ffffff, rgba(0,0,0,0)),
        radial-gradient(1px 1px at 40px 70px, #e0e0e0, rgba(0,0,0,0)),
        radial-gradient(1px 1px at 50px 160px, #ffffff, rgba(0,0,0,0)),
        radial-gradient(2px 2px at 90px 40px, #ffffff, rgba(0,0,0,0)),
        radial-gradient(2px 2px at 130px 80px, #c0c0c0, rgba(0,0,0,0)),
        radial-gradient(1px 1px at 160px 120px, #ffffff, rgba(0,0,0,0)),
        radial-gradient(1.5px 1.5px at 250px 180px, #ffffff, rgba(0,0,0,0)),
        radial-gradient(1px 1px at 300px 50px, #e0e0e0, rgba(0,0,0,0)),
        radial-gradient(2px 2px at 350px 220px, #ffffff, rgba(0,0,0,0));
    background-repeat: repeat;
    background-size: 400px 300px;
    opacity: 0.6;
    z-index: 0;
    pointer-events: none;
}

/* --- REALISTIC SHOOTING STARS --- */
.star-container {
    position: fixed;
    top: 0; left: 0; width: 100vw; height: 100vh;
    pointer-events: none;
    z-index: 1;
    overflow: hidden;
}

.meteor {
    position: absolute;
    width: 3px;
    height: 3px;
    background: #fff;
    border-radius: 50%;
    box-shadow: 0 0 10px 2px rgba(255, 255, 255, 0.8);
    opacity: 0;
}

.meteor::before {
    content: '';
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    width: 80px;
    height: 1px;
    background: linear-gradient(90deg, rgba(255,255,255,1), transparent);
}

@keyframes flash-and-shoot {
    0% { transform: translate(0, 0) rotate(-45deg); opacity: 0; }
    2% { opacity: 1; }
    6% { transform: translate(-300px, 300px) rotate(-45deg); opacity: 0; }
    100% { transform: translate(-300px, 300px) rotate(-45deg); opacity: 0; }
}

.m1 { top: 10%; left: 80%; animation: flash-and-shoot 6s infinite 0.5s ease-in; }
.m2 { top: 5%; left: 50%; animation: flash-and-shoot 8s infinite 2.5s ease-in; }
.m3 { top: 30%; left: 90%; animation: flash-and-shoot 5s infinite 1.2s ease-in; transform: scale(0.6); }
.m4 { top: -10%; left: 60%; animation: flash-and-shoot 9s infinite 3.8s ease-in; transform: scale(1.2); }
.m5 { top: 20%; left: 110%; animation: flash-and-shoot 7s infinite 0.8s ease-in; transform: scale(0.8); }
.m6 { top: 15%; left: 40%; animation: flash-and-shoot 10s infinite 4.5s ease-in; transform: scale(0.5); }
.m7 { top: -5%; left: 70%; animation: flash-and-shoot 6.5s infinite 2.1s ease-in; transform: scale(0.9); }

/* HEADER */
.title {
    text-align: center;
    font-size: 2.8rem;
    font-weight: 800;
    letter-spacing: 2px;
    text-shadow: 0 0 20px rgba(255,255,255,0.2);
    position: relative;
    z-index: 2;
}

.subtitle {
    text-align: center;
    opacity: 0.7;
    margin-bottom: 20px;
    font-size: 1.1rem;
    position: relative;
    z-index: 2;
}

/* CARD */
.card {
    background: rgba(255,255,255,0.03);
    border-radius: 16px;
    padding: 20px;
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.08);
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
    margin-bottom: 20px;
    position: relative;
    z-index: 2;
}

/* STELLARIUM */
iframe {
    border-radius: 12px;
    width: 100%;
    filter: brightness(0.9) contrast(1.1);
    border: none;
}

/* --- APOD CLEAN LAYOUT --- */
.apod-wrapper {
    display: flex;
    justify-content: center;
    align-items: center;
    position: relative;
    width: 100%;
    margin-top: 10px;
}

.apod-wrapper img {
    max-width: 100%;
    max-height: 420px;
    width: auto;
    height: auto;
    border-radius: 12px;
    object-fit: contain;
    box-shadow: 0 5px 25px rgba(0,0,0,0.5);
    transition: all 0.3s ease;
}

.apod-overlay {
    position: absolute;
    inset: 0;
    background: rgba(0,0,0,0.6);
    border-radius: 12px;
    opacity: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 20px;
    transition: opacity 0.3s ease;
    backdrop-filter: blur(3px);
}

.apod-wrapper:hover .apod-overlay {
    opacity: 1;
}

.apod-wrapper:hover img {
    transform: scale(0.98);
}

/* --- HOLOGRAPHIC 3D ISS ORBIT WITH HOVER --- */
.iss-wrap {
    text-align: center;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
}

.iss-hover-area {
    position: relative;
    width: 100%;
    padding: 20px 0;
    border-radius: 12px;
    overflow: hidden;
}

.iss-overlay {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.7);
    backdrop-filter: blur(4px);
    opacity: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 15px;
    transition: opacity 0.3s ease;
    border-radius: 12px;
    z-index: 10;
}

.iss-hover-area:hover .iss-overlay {
    opacity: 1;
}

.holo-earth {
    position: relative;
    width: 100px;
    height: 100px;
    margin: 20px auto 30px auto;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 30%, rgba(0, 210, 255, 0.5), rgba(0, 0, 40, 0.9));
    box-shadow: 0 0 25px rgba(0, 210, 255, 0.4), inset -10px -10px 20px rgba(0,0,0,0.8);
    transform-style: preserve-3d;
    transform: perspective(400px) rotateX(65deg);
}

.holo-orbit {
    position: absolute;
    top: -30px; left: -30px; right: -30px; bottom: -30px;
    border: 2px dashed rgba(255, 255, 255, 0.3);
    border-radius: 50%;
    animation: spin-orbit 6s linear infinite;
    transform-style: preserve-3d;
}

.holo-iss {
    position: absolute;
    top: -8px;
    left: 50%;
    margin-left: -8px;
    width: 16px; 
    height: 16px;
    background: #fff;
    border-radius: 50%;
    box-shadow: 0 0 15px 5px rgba(255,255,255,0.8);
    transform: rotateX(-65deg);
}

@keyframes spin-orbit {
    0% { transform: rotateZ(0deg); }
    100% { transform: rotateZ(360deg); }
}

.coords-badge {
    font-size: 0.95rem;
    opacity: 0.9;
    margin-top: 15px;
    background: rgba(255, 255, 255, 0.1);
    color: #fff;
    border: 1px solid rgba(255, 255, 255, 0.2);
    padding: 6px 16px;
    border-radius: 8px;
    display: inline-block;
    font-family: monospace;
    letter-spacing: 1px;
    backdrop-filter: blur(5px);
}

.status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    background-color: #00ffcc;
    border-radius: 50%;
    margin-right: 8px;
    box-shadow: 0 0 8px #00ffcc;
    animation: pulse-dot 2s infinite;
}

@keyframes pulse-dot {
    0% { opacity: 1; }
    50% { opacity: 0.4; }
    100% { opacity: 1; }
}

</style>

<div class="static-stars"></div>
<div class="star-container">
    <div class="meteor m1"></div>
    <div class="meteor m2"></div>
    <div class="meteor m3"></div>
    <div class="meteor m4"></div>
    <div class="meteor m5"></div>
    <div class="meteor m6"></div>
    <div class="meteor m7"></div>
</div>
""", unsafe_allow_html=True)

# ---------- FUNCTIONS ----------
@st.cache_data
def get_apod(d):
    try:
        # REPLACE the URL below with your actual Render URL!
        backend_url = "https://starstruck-apnh.onrender.com" 
        
        res = requests.get(f"{backend_url}/apod?date={d}", timeout=10)
        data = res.json()
        if "url" in data:
            return data
    except:
        pass
    return {
        "url": DUMMY_IMAGE_URL,
        "title": "A glimpse of the cosmos",
        "explanation": "A beautiful view of the universe."
    }

@st.cache_data(ttl=10)
def get_iss():
    try:
        # Disguise our Python script as a standard Google Chrome web browser
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        # Hitting the secure HTTPS API
        res = requests.get("https://api.wheretheiss.at/v1/satellites/25544", headers=headers, timeout=10)
        
        # This forces Python to recognize if the API returned an error code (like 403 Forbidden or 429 Too Many Requests)
        res.raise_for_status() 
        
        data = res.json()
        return {
            "iss_position": {
                "latitude": data["latitude"],
                "longitude": data["longitude"]
            }
        }
    except Exception as e:
        # Instead of just returning True, we return the EXACT error message to debug it
        return {"error": str(e)}

# ---------- HEADER ----------
st.markdown('<div class="title">🌌 Vecna Day</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">A moment in the universe, just for you</div>', unsafe_allow_html=True)

# ---------- DATE ----------
col_date1, col_date2, col_date3 = st.columns([1, 1, 1])
with col_date2:
    selected_date = st.date_input("Date", value=date.today(), label_visibility="collapsed")

# ---------- DATA ----------
apod = get_apod(selected_date.strftime("%Y-%m-%d"))
iss = get_iss()

# ---------- SKY ----------
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown(f"### 🔭 Well something shifted in the sky that day — **{selected_date.strftime('%B %d, %Y')}**")

st.iframe(
    f"https://stellarium-web.org/?lat=18.5204&lng=73.8567&date={selected_date.strftime('%Y-%m-%d')}T00:00:00&fov=90&constellations=true&ground=false",
    height=450
)
st.markdown('</div>', unsafe_allow_html=True)

# ---------- BOTTOM ROW ----------
# Keeping the exact proportions for the bottom row layout
col1, col2 = st.columns([1.4, 0.6])

# 🌠 APOD 
with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(f"### 🌠 Thats how the sky lit up when you were born")
    
    st.markdown(f"""
    <div class="apod-wrapper">
        <img src="{apod.get('url', DUMMY_IMAGE_URL)}" 
             alt="Astronomy Picture of the Day" 
             onerror="this.onerror=null; this.src='{DUMMY_IMAGE_URL}';">
        <div class="apod-overlay">
            <h4 style="margin:0; text-shadow: 0 2px 4px rgba(0,0,0,0.8);">{apod.get('title', 'Celestial View')}</h4>
            <p style="font-size: 0.9em; opacity: 0.9;">And when you fall asleep tonight just remember that we lay under the same stars</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# 🛰️ ISS 
with col2:
    st.markdown('<div class="card iss-wrap">', unsafe_allow_html=True)
    st.markdown("### 🛰️ Station Telemetry")

    if "error" not in iss:
        lat = float(iss["iss_position"]["latitude"])
        lon = float(iss["iss_position"]["longitude"])

        # FLUSHED LEFT: This prevents Streamlit from rendering the HTML as a grey code block
        st.markdown(f"""
<div class="iss-hover-area">
    <div class="iss-overlay">
        <h4 style="margin:0; text-shadow: 0 2px 4px rgba(0,0,0,0.8);">Looking up at you!</h4>
        <p style="font-size: 0.9em; opacity: 0.9;">And take a piece of my heart, and make it all your own, So when we are apart You'll never be alone.</p>
    </div>
    <div class="holo-earth">
        <div class="holo-orbit">
            <div class="holo-iss"></div>
        </div>
    </div>
    <div class='coords-badge'>
        <span class='status-dot'></span>LIVE ORBIT<br>
        <span style="opacity:0.7; font-size:0.8rem;">LAT:</span> {lat:07.2f} <span style="opacity:0.7; font-size:0.8rem; margin-left:10px;">LON:</span> {lon:07.2f}
    </div>
</div>
        """, unsafe_allow_html=True)
    
    
    else:
        
        # The deeply poetic and personal fallback message
        st.markdown(f"""
        <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 200px; text-align: center;">
            <h4 style="color: #ff3366; margin:0; letter-spacing: 1px; text-shadow: 0 0 10px rgba(255, 51, 102, 0.4);">SIGNAL LOST</h4>
            <p style="font-size: 1rem; opacity: 0.85; margin-top: 15px; font-style: italic; line-height: 1.6;">
                "The signal is lost. And maybe you are, too...<br>
                but isn't everyone sometimes?<br>
                Whenever you feel like that, just remember:<br>
                you've got me, and you've got the stars,<br>
                to just sit here with you in peace." ✨
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
    
# ---------- FOOTER ----------
st.markdown("""
<hr style="border: none; border-top: 1px solid rgba(255,255,255,0.1); margin: 50px 0 30px 0;">
<div style="text-align: center; padding-bottom: 40px; opacity: 0.8; font-style: italic; line-height: 1.8; font-size: 1.05rem;">
    "Sometimes the satellite signal is lost, And maybe you are, too... but isn't everyone sometimes?<br>
    Whenever you feel like that, just remember: you've got me, and you've got the stars,<br>
    to just sit here with you in peace." ✨
</div>
""", unsafe_allow_html=True)    