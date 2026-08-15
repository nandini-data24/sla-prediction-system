from fastapi import FastAPI
from pydantic import BaseModel
import joblib

app = FastAPI()

model = joblib.load('sla_model.pkl')
le_group = joblib.load('group_encoder.pkl')
le_day = joblib.load('day_encoder.pkl')

class Ticket(BaseModel):
    priority: int
    reopen_count: int
    num_reassignments: int
    hour_opened: int
    day_of_week: str
    short_description_length: int
    assignment_group: str

@app.post("/predict")
def predict(ticket: Ticket):
    group_enc = le_group.transform([ticket.assignment_group])[0]
    day_enc = le_day.transform([ticket.day_of_week])[0]
    
    input_data = [[
        ticket.priority,
        ticket.reopen_count,
        ticket.num_reassignments,
        ticket.hour_opened,
        ticket.short_description_length,
        group_enc,
        day_enc
    ]]
    
    prediction = model.predict(input_data)[0]
    probability = model.predict_proba(input_data)[0][1]
    
    return {
        "prediction": int(prediction),
        "risk_percentage": round(probability * 100, 1)
    }