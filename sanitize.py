import pandas as pd
import numpy as np
import warnings

warnings.filterwarnings('ignore')

file_path = 'cleaned_marketing_data_production.csv'
df = pd.read_csv(file_path)

print(f"Loaded: {df.shape[0]} rows x {df.shape[1]} columns")

# Count blanks before
blanks_before = df.isna().sum().sum() + df.select_dtypes(include='object').apply(lambda c: (c.str.strip() == '').sum()).sum()
print(f"Total blank/NaN cells before sanitization: {blanks_before}")

# 1. Strip leading/trailing whitespace across all string columns
str_cols = df.select_dtypes(include='object').columns
for col in str_cols:
    df[col] = df[col].astype(str).str.strip()
    # Convert leftover 'nan' string literals and empty strings to actual NaN for uniform handling
    df[col] = df[col].replace({'nan': np.nan, '': np.nan})

# 2. Fill blank categorical cells with specified defaults
df['Promo_Code_Used'] = df['Promo_Code_Used'].fillna('No Promo')
df['Attribution_Model'] = df['Attribution_Model'].fillna('Last Touch')

# Fill remaining categorical columns with 'Unassigned'
str_cols_remaining = df.select_dtypes(include='object').columns
for col in str_cols_remaining:
    df[col] = df[col].fillna('Unassigned')

# 3. Ensure numeric KPI columns have zero NaN
numeric_kpis = ['ROAS', 'Cost_Per_Acquisition_CPA', 'CTR_Pct', 'Ad_Spend_USD', 'Revenue_Generated_USD']
for col in numeric_kpis:
    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# Also fill any remaining numeric NaNs across the entire dataframe
for col in df.select_dtypes(include='number').columns:
    df[col] = df[col].fillna(0)

# 4. Save and verify
blanks_after = df.isna().sum().sum() + df.select_dtypes(include='object').apply(lambda c: (c == '').sum()).sum()

try:
    df.to_csv(file_path, index=False)
    saved_to = file_path
except PermissionError:
    saved_to = file_path.replace('.csv', '_sanitized.csv')
    df.to_csv(saved_to, index=False)

print("=" * 55)
print("   Data Sanitization - Verification Report")
print("=" * 55)
print(f"Total blank/NaN cells remaining : {blanks_after}")
print(f"Saved to                        : {saved_to}")
print("=" * 55)

# Per-column null breakdown for full transparency
null_check = df.isna().sum()
if null_check.sum() == 0:
    print("ALL COLUMNS VERIFIED: 0 nulls across all 34 columns.")
else:
    print("Columns still containing nulls:")
    print(null_check[null_check > 0])
