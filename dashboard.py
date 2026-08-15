import streamlit as st
import pandas as pd
import requests
import joblib
import winsound
from datetime import datetime, timedelta
from database import init_db, save_prediction, get_history

# Initialize database
init_db()

# Load encoders
le_group = joblib.load('group_encoder.pkl')
le_day = joblib.load('day_encoder.pkl')

# Load data for charts
df = pd.read_csv('service_now_tickets.csv')

st.set_page_config(page_title="SLA Predictor", layout="wide")

# Dark/Light Theme Toggle
theme = st.sidebar.radio("🎨 Theme", ["Light", "Dark"])
if theme == "Dark":
    st.markdown("""
        <style>
        .stApp { background-color: #1a1a2e; color: white; }
        .stSidebar { background-color: #16213e; }
        </style>
    """, unsafe_allow_html=True)

st.title("🔮 IT Ticket SLA Violation Predictor")
st.markdown("**AI-powered prediction for SLA compliance**")

# ========== LIVE CLOCK ==========
st.sidebar.subheader("🕒 Live Clock")
st.sidebar.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

# ========== SIDEBAR CHARTS ==========
st.sidebar.header("📊 SLA Analytics")
priority_violation = df.groupby('priority')['sla_violation'].mean() * 100
st.sidebar.bar_chart(priority_violation)
st.sidebar.caption("SLA Violation % by Priority")

group_violation = df.groupby('assignment_group')['sla_violation'].mean() * 100
st.sidebar.bar_chart(group_violation)
st.sidebar.caption("SLA Violation % by Team")

# ========== PREDICTION HISTORY ==========
st.sidebar.subheader("📜 Prediction History")
history_df = get_history()
if not history_df.empty:
    st.sidebar.dataframe(history_df[['timestamp', 'priority', 'risk', 'prediction']].head(5))
else:
    st.sidebar.write("No history yet")

# ========== TABS ==========
tab1, tab2 = st.tabs(["📝 Single Prediction", "📁 Batch Prediction"])

# ========== SINGLE PREDICTION ==========
with tab1:
    st.subheader("Enter Ticket Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        priority = st.selectbox("Priority (1=Highest)", [1,2,3,4])
        reopen_count = st.number_input("Reopen Count", 0, 5, 0)
        reassignments = st.number_input("Reassignments", 0, 5, 0)
    
    with col2:
        hour = st.slider("Hour Opened", 0, 23, 12)
        day = st.selectbox("Day", ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'])
        desc_length = st.slider("Description Length", 10, 200, 50)
    
    group = st.selectbox("Assignment Group", ['Network','Hardware','Software','Security','Database'])
    
    if st.button("🚨 Predict SLA Violation", type="primary"):
        try:
            response = requests.post("http://localhost:8000/predict", json={
                "priority": priority,
                "reopen_count": reopen_count,
                "num_reassignments": reassignments,
                "hour_opened": hour,
                "day_of_week": day,
                "short_description_length": desc_length,
                "assignment_group": group
            })
            
            result = response.json()
            prediction = result['prediction']
            proba = result['risk_percentage']
            
            pred_text = "HIGH" if prediction == 1 else "LOW"
            save_prediction(priority, reassignments, proba, pred_text)
            
            # ========== RISK METER ==========
            if prediction == 1:
                winsound.Beep(1000, 500)
                
                st.markdown("""
                <div style="background-color:#ff0000;padding:20px;border-radius:10px;text-align:center;">
                    <h1 style="color:white;font-size:48px;">🚨 HIGH RISK</h1>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style="background-color:#f8d7da;padding:20px;border-radius:10px;border-left:10px solid #dc3545;">
                    <h2 style="color:#721c24;">⚠️ RISK: {proba:.0f}%</h2>
                    <p style="font-size:20px;">🔴 Immediate action required!</p>
                </div>
                """, unsafe_allow_html=True)
                
                # ========== COUNTDOWN TIMER ==========
                deadline = datetime.now() + timedelta(hours=4)
                st.info(f"⏳ SLA Deadline: {deadline.strftime('%H:%M:%S')}")
                st.warning("⏰ Time left: 4 hours")
                
                # ========== AI RECOMMENDATION ==========
                st.success("🤖 AI Recommendation: Escalate to senior team immediately. Ticket has high priority and multiple reassignments.")
                
            else:
                st.markdown("""
                <div style="background-color:#28a745;padding:20px;border-radius:10px;text-align:center;">
                    <h1 style="color:white;font-size:48px;">✅ LOW RISK</h1>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style="background-color:#d4edda;padding:20px;border-radius:10px;border-left:10px solid #28a745;">
                    <h2 style="color:#155724;">✅ RISK: {proba:.0f}%</h2>
                    <p style="font-size:20px;">🟢 Normal handling is fine.</p>
                </div>
                """, unsafe_allow_html=True)
                
                st.balloons()
                st.success("🎉 Ticket is under control.")
                
        except Exception as e:
            st.error(f"API Error: {e}")

# ========== BATCH PREDICTION ==========
with tab2:
    st.subheader("Upload CSV for Batch Prediction")
    uploaded_file = st.file_uploader("Choose CSV", type=['csv'])
    
    if uploaded_file:
        batch_df = pd.read_csv(uploaded_file)
        st.write(f"Loaded {len(batch_df)} tickets")
        
        if st.button("Run Batch Prediction"):
            results = []
            for i, row in batch_df.iterrows():
                try:
                    response = requests.post("http://localhost:8000/predict", json={
                        "priority": int(row['priority']),
                        "reopen_count": int(row['reopen_count']),
                        "num_reassignments": int(row['num_reassignments']),
                        "hour_opened": int(row['hour_opened']),
                        "day_of_week": row['day_of_week'],
                        "short_description_length": int(row['short_description_length']),
                        "assignment_group": row['assignment_group']
                    })
                    r = response.json()
                    results.append({
                        'Ticket': i+1,
                        'Risk %': r['risk_percentage'],
                        'Prediction': 'HIGH' if r['prediction'] == 1 else 'LOW'
                    })
                except:
                    results.append({
                        'Ticket': i+1,
                        'Risk %': 'Error',
                        'Prediction': 'Error'
                    })
            
            result_df = pd.DataFrame(results)
            st.dataframe(result_df)
            
            high_count = len([r for r in results if r.get('Prediction') == 'HIGH'])
            st.metric("High Risk Tickets", high_count)

# ========== FOOTER ==========
st.divider()
st.caption("💡 Features: Single/Batch Prediction | Risk Meter | Countdown Timer | AI Recommendation | History")