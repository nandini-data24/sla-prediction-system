import pandas as pd

# Load the real dataset
print("Loading real dataset...")
df = pd.read_csv('data/incident_event_log.csv')

# Select only the columns we need
columns_needed = [
    'made_sla', 'reassignment_count', 'reopen_count',
    'priority', 'assignment_group', 'opened_at'
]
df = df[columns_needed].copy()

# Drop rows with missing values in these columns
df = df.dropna(subset=columns_needed)

# Convert 'made_sla' (TRUE/FALSE) to 1/0
# FALSE (SLA violated) -> 1 (our target)
# TRUE (SLA met) -> 0
df['sla_violation'] = df['made_sla'].apply(lambda x: 1 if str(x).upper() == 'FALSE' else 0)
df = df.drop(columns=['made_sla'])

# Convert 'opened_at' to datetime and extract features
df['opened_at'] = pd.to_datetime(df['opened_at'], dayfirst=True, errors='coerce')
df['hour_opened'] = df['opened_at'].dt.hour
df['day_of_week'] = df['opened_at'].dt.dayofweek
df = df.drop(columns=['opened_at'])

# Drop rows where date conversion failed
df = df.dropna()

# Save the processed dataset
df.to_csv('data/processed_tickets.csv', index=False)

print(f"Processed data saved.")
print(f"Total rows: {len(df)}")
print(f"Columns: {list(df.columns)}")
print(f"SLA violation rate: {df['sla_violation'].mean():.1%}")
print(f"\nFirst 5 rows:")
print(df.head())