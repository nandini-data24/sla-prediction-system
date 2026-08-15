import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score
from sklearn.preprocessing import LabelEncoder
import joblib

df = pd.read_csv('service_now_tickets.csv')

le_group = LabelEncoder()
le_day = LabelEncoder()

df['assignment_group_enc'] = le_group.fit_transform(df['assignment_group'])
df['day_of_week_enc'] = le_day.fit_transform(df['day_of_week'])

features = ['priority', 'reopen_count', 'num_reassignments', 
            'hour_opened', 'short_description_length', 
            'assignment_group_enc', 'day_of_week_enc']

X = df[features]
y = df['sla_violation']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print(f"Accuracy: {accuracy_score(y_test, y_pred):.2%}")
print(f"Precision: {precision_score(y_test, y_pred):.2%}")
print(f"Recall: {recall_score(y_test, y_pred):.2%}")

joblib.dump(model, 'sla_model.pkl')
joblib.dump(le_group, 'group_encoder.pkl')
joblib.dump(le_day, 'day_encoder.pkl')

print("Model saved successfully!")