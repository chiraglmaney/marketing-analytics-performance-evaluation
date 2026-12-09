import pandas as pd
import warnings

# Suppress pandas warnings for cleaner output
warnings.filterwarnings('ignore')

cleaned_file = 'cleaned_marketing_data_final.csv'
raw_file = 'Marketing Analytics.xlsx'

# 1. Read files
print("Reading datasets...")
df_clean = pd.read_csv(cleaned_file)
print(f"Missing Launch_Date values before patch: {df_clean['Launch_Date'].isna().sum()}")

df_raw = pd.read_excel(raw_file, sheet_name='Raw_Data')

# 2. Deduplicate raw data to align row-for-row with cleaned dataset
df_raw_dedup = df_raw.drop_duplicates(subset=['Campaign_ID', 'Lead_ID']).reset_index(drop=True)

# 3 & 4. Parse Launch_Date flexibly and overwrite in cleaned dataset
print("Parsing and formatting Launch_Date...")
# format='mixed' handles multiple different formats within the same column
parsed_dates = pd.to_datetime(df_raw_dedup['Launch_Date'], format='mixed', dayfirst=True, errors='coerce')
df_clean['Launch_Date'] = parsed_dates.dt.strftime('%Y-%m-%d')

# 5. Verify exactly 0 null values
null_count = df_clean['Launch_Date'].isna().sum()
print(f"Missing Launch_Date values after patch: {null_count}")

# Save Outputs
try:
    df_clean.to_csv(cleaned_file, index=False)
    print(f"Successfully patched {cleaned_file}!")
except PermissionError:
    fallback_file = cleaned_file.replace('.csv', '_patched.csv')
    df_clean.to_csv(fallback_file, index=False)
    print(f"Permission denied for {cleaned_file}. Saved patched dataset to {fallback_file} instead.")
