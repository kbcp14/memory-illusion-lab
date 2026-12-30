import pandas as pd
import json

base = r'C:\Users\spand\.gemini\antigravity\scratch\memory-illusion-lab\ml\data\processed'
art  = r'C:\Users\spand\.gemini\antigravity\scratch\memory-illusion-lab\ml\artifacts'

train = pd.read_csv(f'{base}/features_train.csv')
val   = pd.read_csv(f'{base}/features_val.csv')
test  = pd.read_csv(f'{base}/features_test.csv')
df_all = pd.read_csv(f'{base}/features_all.csv')

print("=== SPLIT VALIDATION ===")
print(f"Train: {len(train)} rows, {train['participant_id'].nunique()} participants")
print(f"Val:   {len(val)} rows, {val['participant_id'].nunique()} participants")
print(f"Test:  {len(test)} rows, {test['participant_id'].nunique()} participants")

train_p = set(train['participant_id'].unique())
val_p   = set(val['participant_id'].unique())
test_p  = set(test['participant_id'].unique())
print(f"Train-Val overlap:  {len(train_p & val_p)} (should be 0)")
print(f"Train-Test overlap: {len(train_p & test_p)} (should be 0)")
print(f"Val-Test overlap:   {len(val_p & test_p)} (should be 0)")
print(f"Total unique participants: {len(train_p | val_p | test_p)}")

for name, df in [('Train', train), ('Val', val), ('Test', test)]:
    rate = df['lure_recalled'].mean()
    print(f"{name} false recall rate: {rate:.4f} ({df['lure_recalled'].sum()}/{len(df)})")

print("\n=== RETENTION BUG ANALYSIS ===")
print("retention_interval NaN count:", df_all['retention_interval'].isna().sum())
print("sleep_condition distribution:", df_all['sleep_condition'].value_counts().to_dict())
print("is_delayed distribution:", df_all['is_delayed'].value_counts().to_dict())

imm = df_all[df_all['sleep_condition'] == 'immediate']
print("Sample immediate rows:")
print(imm[['participant_id','lure_word','sleep_condition','retention_interval','is_delayed']].head(3).to_string())
print("\nFalse recall by sleep_condition:")
print(df_all.groupby('sleep_condition')['lure_recalled'].agg(['mean','sum','count']))
