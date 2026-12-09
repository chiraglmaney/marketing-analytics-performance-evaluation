import pandas as pd
import warnings

warnings.filterwarnings('ignore')

input_file = 'cleaned_marketing_data_final_patched.csv'
output_file = 'cleaned_marketing_data_production.csv'

# 1. Read the patched dataset
df = pd.read_csv(input_file)
print(f"Input: {len(df)} rows x {len(df.columns)} columns")

# 2. Drop redundant / duplicate columns
drop_cols = ['Target_Location', 'Campaign_Name_Channel', 'Extracted_Campaign_Type', 'Extracted_Channel']
existing_drops = [c for c in drop_cols if c in df.columns]
df = df.drop(columns=existing_drops)
print(f"Dropped {len(existing_drops)} redundant columns: {existing_drops}")

# 3. Reorder remaining 34 columns logically
final_order = [
    'Campaign_ID', 'Lead_ID', 'State', 'City',
    'Marketing_Channel', 'Campaign_Type', 'Campaign_Quarter', 'Target_Audience', 'Device_Type', 'Content_Type',
    'Launch_Date', 'Click_Timestamp', 'Lead_Stage', 'Lead_Score', 'Email_Opens', 'Time_On_Site_Seconds',
    'Pages_Viewed', 'Bounce_Flag', 'Promo_Code_Used', 'Attribution_Model',
    'Ad_Spend_USD', 'Impressions', 'Clicks', 'Conversions', 'Revenue_Generated_USD',
    'CTR_Pct', 'Conversion_Rate_Pct', 'Cost_Per_Click_CPC', 'Cost_Per_Mille_CPM', 'Cost_Per_Acquisition_CPA', 'ROAS',
    'Predicted_Customer_LTV', 'Churn_Risk_Score', 'Customer_Satisfaction_Rating'
]

# Verify all expected columns exist
missing = [c for c in final_order if c not in df.columns]
extra = [c for c in df.columns if c not in final_order]
if missing:
    print(f"WARNING - Missing columns: {missing}")
if extra:
    print(f"NOTE - Extra columns not in final order (will be dropped): {extra}")

df = df[final_order]

# 4. Save and verify
total_nulls = df.isna().sum().sum()

try:
    df.to_csv(output_file, index=False)
    saved_to = output_file
except PermissionError:
    saved_to = output_file.replace('.csv', '_v2.csv')
    df.to_csv(saved_to, index=False)

print("=" * 50)
print("   Final Column Cleanup - Confirmation")
print("=" * 50)
print(f"Rows           : {len(df)}")
print(f"Columns        : {len(df.columns)}")
print(f"Total Nulls    : {total_nulls}")
print(f"Saved to       : {saved_to}")
print("=" * 50)
