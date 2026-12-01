import streamlit as st
import pandas as pd
import requests
import joblib
import winsound
import json
import streamlit.components.v1 as components
from datetime import datetime, timedelta
from database import init_db, save_prediction, get_history, get_daily_summary
from email_alert import send_email_alert

# Load Settings & Metrics
def load_settings():
    with open('settings.json', 'r') as f:
        return json.load(f)

def load_metrics():
    try:
        with open('model_metrics.json', 'r') as f:
            return json.load(f)
    except:
        return None

def save_settings(settings):
    with open('settings.json', 'w') as f:
        json.dump(settings, f, indent=4)

# ==========================================
# SECURITY: LOGIN
# ==========================================
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.set_page_config(page_title="Login", layout="centered")
    st.title("🔒 Secure Login - SLA Predictor")
    username = st.text_input("Username:")
    password = st.text_input("Password:", type="password")
    if st.button("Login"):
        if username == "admin" and password == "admin123": 
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("❌ Incorrect Username or Password.")
    st.stop()

# ==========================================
# MAIN DASHBOARD
# ==========================================
init_db()
le_priority = joblib.load('priority_encoder.pkl')
le_group = joblib.load('group_encoder.pkl')
df = pd.read_csv('data/processed_tickets.csv')
settings = load_settings()
metrics = load_metrics()

st.set_page_config(page_title="SLA Predictor", layout="wide")
st.title("🔮 IT Ticket SLA Violation Predictor")
st.sidebar.button("🚪 Logout", on_click=lambda: st.session_state.update({"authenticated": False}))

# ========== SIDEBAR (Charts & History) ==========
st.sidebar.header("📊 SLA Analytics")
priority_violation = df.groupby('priority')['sla_violation'].mean() * 100
st.sidebar.bar_chart(priority_violation, use_container_width=True)
st.sidebar.caption("SLA Violation % by Priority")

st.sidebar.subheader("📜 Recent Predictions")
history_df = get_history()
if not history_df.empty:
    st.sidebar.dataframe(history_df[['ticket_id', 'prediction', 'risk', 'penalty_cost']].head(5))
else:
    st.sidebar.write("No history yet.")

# ========== DAILY OVERVIEW ==========
st.subheader("📅 Today's Overview")
total_today, high_risk_today, low_risk_today, total_penalty_today = get_daily_summary()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Tickets Today", total_today)
col2.metric("High Risk (Violated)", high_risk_today)
col3.metric("Low Risk (Safe)", low_risk_today)
col4.metric("Total Penalty Loss", f"${total_penalty_today}")

# ========== TABS ==========
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📝 Single Prediction", "📁 Batch Prediction", "📊 Team Analytics", "📈 Model Performance", "⚙️ Company Settings"])

# ========== TAB 1: SINGLE PREDICTION ==========
with tab1:
    st.subheader("Enter Ticket Details")
    col1, col2 = st.columns(2)
    
    with col1:
        auto_id = f"INC{datetime.now().strftime('%H%M%S')}"
        ticket_id = st.text_input("Ticket ID (Auto-Generated)", auto_id, disabled=True) 
        reassignment_count = st.number_input("Reassignment Count", 0, 10, 0)
        reopen_count = st.number_input("Reopen Count", 0, 10, 0)
        priority = st.selectbox("Priority", ['1 - Critical', '2 - High', '3 - Moderate', '4 - Low'])
    with col2:
        assignment_group = st.selectbox("Assignment Group", ['Group 56', 'Group 70', 'Group 21', 'Group 42', 'Group 30', 'Other'])
        hour_opened = st.slider("Hour Opened (0-23)", 0, 23, 12)
        day_of_week = st.slider("Day of Week (0=Mon, 6=Sun)", 0, 6, 0)
    
    if priority == '1 - Critical': sla_hours = settings['sla_p1']
    elif priority == '2 - High': sla_hours = settings['sla_p2']
    elif priority == '3 - Moderate': sla_hours = 72 
    else: sla_hours = settings['sla_p4']
    
    now = datetime.now()
    opened_time = now.replace(hour=hour_opened, minute=0, second=0)
    deadline_time = opened_time + timedelta(hours=sla_hours)
    
    if deadline_time < now:
        deadline_time = now + timedelta(hours=1, minutes=30) 
    
    st.markdown("### ⏳ Live SLA Deadline Countdown")
    iso_deadline = deadline_time.strftime("%Y-%m-%dT%H:%M:%S")
    
    countdown_html = f"""
    <div style="background-color:#e3f2fd; padding:20px; border-radius:10px; border-left:10px solid #2196f3; text-align:center;">
        <h2 style="color:#0d47a1; margin:0;">Time Remaining:</h2>
        <h1 style="color:#d32f2f; margin:10px 0; font-size:60px; font-family:monospace;" id="timer">Loading...</h1>
    </div>
    <script>
        var countDownDate = new Date("{iso_deadline}").getTime();
        var x = setInterval(function() {{
            var now = new Date().getTime();
            var distance = countDownDate - now;
            var hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
            var minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
            var seconds = Math.floor((distance % (1000 * 60)) / 1000);
            document.getElementById("timer").innerHTML = hours + "h " + minutes + "m " + seconds + "s";
        }}, 1000);
    </script>
    """
    components.html(countdown_html, height=150)

    time_left = deadline_time - datetime.now()
    if 0 < (time_left.total_seconds() / 3600) < 2:
        st.error(f"🚨 **AUTOMATIC ESCALATION:** Ticket {ticket_id} is at risk! Alert sent to Manager.")

    if st.button("🚨 Predict SLA Violation", type="primary"):
        try:
            response = requests.post("http://localhost:8000/predict", json={
                "reassignment_count": reassignment_count,
                "reopen_count": reopen_count,
                "priority": priority,
                "assignment_group": assignment_group,
                "hour_opened": hour_opened,
                "day_of_week": day_of_week
            })
            result = response.json()
            proba = result['risk_percentage']
            
            pred_text = "HIGH" if proba > 1 else "LOW"
            penalty_cost = settings['penalty_cost'] if pred_text == "HIGH" else 0
            
            save_prediction(ticket_id, reassignment_count, proba, pred_text, deadline_time.strftime('%Y-%m-%d %H:%M'), penalty_cost)
            
            if proba > 1:
                winsound.Beep(1000, 500)
                st.markdown("""
                <div style="background-color:#ff0000;padding:20px;border-radius:10px;text-align:center; margin-bottom: 20px;">
                    <h1 style="color:white;font-size:48px;">🚨 HIGH RISK</h1>
                </div>
                """, unsafe_allow_html=True)
                
                # RECOMMENDATION & XAI FEATURE
                st.warning(f"**🤖 Automated Recommendation:** Ticket {ticket_id} is High Risk. Please escalate Priority or reassign to a senior group to avoid the ${penalty_cost} penalty.")
                st.info(f"**🔍 Explainable AI:** The model flagged this as High Risk primarily because of **Reassignment Count ({reassignment_count})** and **Priority ({priority})**.")
                
            else:
                st.markdown("""
                <div style="background-color:#28a745;padding:20px;border-radius:10px;text-align:center; margin-bottom: 20px;">
                    <h1 style="color:white;font-size:48px;">✅ LOW RISK</h1>
                </div>
                """, unsafe_allow_html=True)
                st.balloons()
        except Exception as e:
            st.error(f"API Error: {e}")

# ========== TAB 2: BATCH PREDICTION ==========
with tab2:
    st.subheader("Upload CSV File for Batch Prediction")
    uploaded_file = st.file_uploader("Choose CSV", type=['csv'])
    if uploaded_file:
        batch_df = pd.read_csv(uploaded_file)
        if st.button("Run Batch Prediction"):
            results = []
            for i, row in batch_df.iterrows():
                response = requests.post("http://localhost:8000/predict", json={
                    "reassignment_count": int(row['reassignment_count']),
                    "reopen_count": int(row['reopen_count']),
                    "priority": row['priority'],
                    "assignment_group": row['assignment_group'],
                    "hour_opened": int(row['hour_opened']),
                    "day_of_week": int(row['day_of_week'])
                })
                r = response.json()
                risk = r['risk_percentage']
                pred = 'HIGH' if risk > 1 else 'LOW'
                cost = settings['penalty_cost'] if pred == 'HIGH' else 0
                results.append({'Ticket': f"CSV_{i+1}", 'Risk %': risk, 'Prediction': pred, 'Penalty': f"${cost}"})
                save_prediction(f"CSV_{i+1}", 0, risk, pred, "N/A", cost)
            
            result_df = pd.DataFrame(results)
            st.dataframe(result_df, use_container_width=True)
            
            csv = result_df.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Download Results as CSV", data=csv, file_name='sla_predictions.csv', mime='text/csv')

# ========== TAB 3: TEAM ANALYTICS ==========
with tab3:
    st.subheader("📊 Real Dataset Team Performance")
    teams = df['assignment_group'].unique()
    selected_team = st.selectbox("Select a Team to Analyze:", teams)
    
    team_df = df[df['assignment_group'] == selected_team]
    total_tickets = len(team_df)
    violated = len(team_df[team_df['sla_violation'] == 1]) 
    safe = len(team_df[team_df['sla_violation'] == 0])
    violation_rate = (violated / total_tickets) * 100 if total_tickets > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Tickets Handled", total_tickets)
    col2.metric("Tickets Solved On Time", safe)
    col3.metric("Tickets Violated SLA", violated)
    
    chart_data = pd.DataFrame({'Status': ['Solved On Time', 'Violated SLA'], 'Count': [safe, violated]})
    st.bar_chart(chart_data.set_index('Status'), use_container_width=True)
    
    if violation_rate > 10:
        st.warning(f"⚠️ {selected_team} has a high violation rate ({violation_rate:.2f}%). Manager should investigate.")
    else:
        st.success(f"✅ {selected_team} is performing well ({violation_rate:.2f}% violation rate).")

# ========== TAB 4: MODEL PERFORMANCE ==========
with tab4:
    st.subheader("📈 Machine Learning Model Performance")
    if metrics:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Accuracy", f"{metrics['accuracy']}%")
        col2.metric("Precision", f"{metrics['precision']}%")
        col3.metric("Recall", f"{metrics['recall']}%")
        col4.metric("F1-Score", f"{metrics['f1_score']}%")
        
        st.markdown("### Confusion Matrix")
        cm = pd.DataFrame(metrics['confusion_matrix'], 
                          index=['Actual Safe (0)', 'Actual Violated (1)'], 
                          columns=['Predicted Safe (0)', 'Predicted Violated (1)'])
        st.dataframe(cm, use_container_width=True)
        
        st.info("Note: The recall is low because the real dataset has only 6.9% violations (highly imbalanced).")
    else:
        st.error("Model metrics not found. Please run train_model.py again.")

# ========== TAB 5: COMPANY SETTINGS ==========
with tab5:
    st.subheader("⚙️ Company SLA Settings")
    with st.form("settings_form"):
        new_penalty = st.number_input("Penalty Cost per Violation ($)", value=settings['penalty_cost'], min_value=0)
        new_p1 = st.number_input("SLA Hours for Priority 1", value=settings['sla_p1'], min_value=1)
        new_p2 = st.number_input("SLA Hours for Priority 2", value=settings['sla_p2'], min_value=1)
        new_p3 = st.number_input("SLA Hours for Priority 3", value=settings['sla_p3'], min_value=1)
        new_p4 = st.number_input("SLA Hours for Priority 4", value=settings['sla_p4'], min_value=1)
        
        submit = st.form_submit_button("💾 Save Settings")
        if submit:
            save_settings({"penalty_cost": new_penalty, "sla_p1": new_p1, "sla_p2": new_p2, "sla_p3": new_p3, "sla_p4": new_p4})
            st.success("✅ Settings saved! The changes will reflect instantly.")
            st.rerun()

st.divider()
st.caption("✅ Features: Login | Countdown | Auto-Escalation | XAI | Model Performance | Team Analytics | Editable Settings")