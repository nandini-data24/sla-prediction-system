from fastapi import FastAPI
from pydantic import BaseModel
import joblib

app = FastAPI()

# Load model and encoders
model = joblib.load('sla_model.pkl')
le_priority = joblib.load('priority_encoder.pkl')
le_group = joblib.load('group_encoder.pkl')

class Ticket(BaseModel):
    reassignment_count: int
    reopen_count: int
    priority: str
    assignment_group: str
    hour_opened: int
    day_of_week: int

@app.post("/predict")
def predict(ticket: Ticket):
    try:
        priority_enc = le_priority.transform([ticket.priority])[0]
    except:
        priority_enc = 0
    
    try:
        group_enc = le_group.transform([ticket.assignment_group])[0]
    except:
        group_enc = 0
    
    input_data = [[
        ticket.reassignment_count,
        ticket.reopen_count,
        priority_enc,
        group_enc,
        ticket.hour_opened,
        ticket.day_of_week
    ]]
    
    prediction = model.predict(input_data)[0]
    probability = model.predict_proba(input_data)[0][1]
    
    return {
        "prediction": int(prediction),
        "risk_percentage": round(probability * 100, 1)
    }F