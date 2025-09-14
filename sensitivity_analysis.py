
import pandas as pd
import numpy as np

#
df = pd.read_csv('Presentation & Analytics Dataset.csv', skiprows=1)

# 
df.columns = (
    df.columns
    .str.strip()
    .str.replace('\n', ' ', regex=False)
    .str.replace('  ', ' ', regex=False)
    .str.replace(' ', '_', regex=False)
)

# 
time_cols = [
    'End-to-End_Time', 'Restaurant_Acceptance', 'Delivery_Request',
    'Courier_Acceptance', 'Trip_to_Restaurant', 'Restaurant_Pickup',
    'Trip_to_Eater', 'Eater_Dropoff', 'Default_Prep_Time', 'Predicted_Prep_Time'
]

#
for col in time_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce') / 60

# s
critical_cols = [
    'End-to-End_Time', 'Restaurant_Acceptance', 'Delivery_Request',
    'Courier_Acceptance', 'Trip_to_Restaurant', 'Restaurant_Pickup'
]
df = df.dropna(subset=[c for c in critical_cols if c in df.columns])



#
dr_reductions = [50, 60, 70]         # %
ca_reductions = [0, 10, 25, 40, 50]  # %
trip_caps = [8, 10, 12]              # min

results = []

for dr in dr_reductions:
    for ca in ca_reductions:
        for cap in trip_caps:
            df_tmp = df.copy()

            # Aplicar simulaciones
            df_tmp['DR_sim'] = df_tmp['Delivery_Request'] * (1 - dr/100)
            df_tmp['CA_sim'] = df_tmp['Courier_Acceptance'] * (1 - ca/100)
            df_tmp['TR_sim'] = df_tmp['Trip_to_Restaurant'].clip(upper=cap)
            df_tmp['TE_sim'] = df_tmp['Trip_to_Eater'].clip(upper=cap)

            
            df_tmp['E2E_sim'] = (
                df_tmp['Restaurant_Acceptance'] +
                df_tmp['DR_sim'] +
                df_tmp['CA_sim'] +
                df_tmp['TR_sim'] +
                df_tmp['Restaurant_Pickup'] +
                df_tmp['TE_sim'] +
                df_tmp['Eater_Dropoff']
            )

            pct_45 = (df_tmp['E2E_sim'] <= 45).mean() * 100
            avg_e2e = df_tmp['E2E_sim'].mean()

            results.append({
                'DR_reduction_%': dr,
                'CA_reduction_%': ca,
                'Trip_cap': cap,
                '%_≤45min': round(pct_45,2),
                'Avg_E2E': round(avg_e2e,2)
            })


df_results = pd.DataFrame(results).sort_values(by='%_≤45min', ascending=False)
print(df_results.to_string(index=False))

