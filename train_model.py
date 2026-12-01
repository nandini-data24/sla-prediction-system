import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.preprocessing import LabelEncoder
import joblib
import json

print("Loading data...")
df = pd.read_csv('data/processed_tickets.csv')

le_priority = LabelEncoder()
le_group = LabelEncoder()
df['priority_enc'] = le_priority.fit_transform(df['priority'])
df['assignment_group_enc'] = le_group.fit_transform(df['assignment_group'])

features = ['reassignment_count', 'reopen_count', 'priority_enc', 'assignment_group_enc', 'hour_opened', 'day_of_week']
X = df[features]
y = df['sla_violation']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

print("Training model...")
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)

# Calculate all metrics
metrics = {
    "accuracy": round(accuracy_score(y_test, y_pred) * 100, 2),
    "precision": round(precision_score(y_test, y_pred) * 100, 2),
    "recall": round(recall_score(y_test, y_pred) * 100, 2),
    "f1_score": round(f1_score(y_test, y_pred) * 100, 2),
    "confusion_matrix": confusion_matrix(y_test, y_pred).tolist()
}

# Save metrics to JSON
with open('model_metrics.json', 'w') as f:
    json.dump(metrics, f)

joblib.dump(model, 'sla_model.pkl')
joblib.dump(le_priority, 'priority_encoder.pkl')
joblib.dump(le_group, 'group_encoder.pkl')

print("Model trained and metrics saved!")