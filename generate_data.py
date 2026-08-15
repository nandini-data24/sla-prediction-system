import pandas as pd
import numpy as np

np.random.seed(42)
n = 10000

data = {
    'priority': np.random.choice([1,2,3,4], n, p=[0.1,0.2,0.4,0.3]),
    'reopen_count': np.random.poisson(0.3, n),
    'num_reassignments': np.random.poisson(0.5, n),
    'hour_opened': np.random.choice(range(24), n),
    'day_of_week': np.random.choice(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'], n),
    'short_description_length': np.random.randint(10, 200, n),
    'assignment_group': np.random.choice(['Network','Hardware','Software','Security','Database'], n)
}

df = pd.DataFrame(data)

score = (
    (df['priority'] == 1) * 0.3 +
    (df['priority'] == 2) * 0.1 +
    df['reopen_count'] * 0.15 +
    df['num_reassignments'] * 0.2 +
    ((df['hour_opened'] >= 18) | (df['hour_opened'] <= 6)) * 0.15
)

df['sla_violation'] = (np.random.random(n) < score).astype(int)

df.to_csv('service_now_tickets.csv', index=False)

print(f"Generated {n} tickets. SLA violation rate: {df['sla_violation'].mean():.1%}")