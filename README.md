SLA Violation Prediction System

Project Overview

This project is an end-to-end Machine Learning system designed to predict SLA (Service Level Agreement) violations for IT incident tickets (simulating a ServiceNow environment).

Features

- Synthetic Data Generation: Creates realistic IT ticket data using Faker.
- Machine Learning Model: Uses classification algorithms to predict if a ticket will violate its SLA.
- Interactive Dashboard: A Streamlit-based dashboard to visualize incident patterns, assignment group efficiency, and model metrics.
- Alerting System: Simulates email alerts for high-risk tickets.

Tech Stack

- Python (pandas, scikit-learn)
- Streamlit & Plotly (for dashboards)
- SQLite (for database storage)

How to Run Locally

1. Clone the repository.
2. Install dependencies: pip install -r requirements.txt
3. Run the dashboard: streamlit run dashboard.py
