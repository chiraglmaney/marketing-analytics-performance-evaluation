import pandas as pd
import numpy as np
import warnings

# Suppress pandas warnings for cleaner output
warnings.filterwarnings('ignore')

file_path = 'Marketing Analytics.xlsx'
sheet_name = 'Raw_Data'
output_path = 'cleaned_marketing_data.csv'

# Load Data
try:
    df = pd.read_excel(file_path, sheet_name=sheet_name)
except Exception as e:
    print(f"Error loading {file_path}: {e}")
    exit(1)

# 3. Eliminate Duplicate Campaign & Lead Records
# Doing deduplication first based on instructions
df = df.drop_duplicates(subset=['Campaign_ID', 'Lead_ID'])

# 1. Split Combined Attributes in Target_Location
if 'Target_Location' in df.columns:
    split_cols = df['Target_Location'].str.split(', ', n=1, expand=True)
    if split_cols.shape[1] == 2:
        df['State'] = split_cols[0]
        df['City'] = split_cols[1]
    else:
        df['State'] = df['Target_Location']
        df['City'] = None

# 2. Disaggregate Campaign Naming Strings
if 'Campaign_Name_Channel' in df.columns:
    campaign_split = df['Campaign_Name_Channel'].str.split('_', expand=True)
    if campaign_split.shape[1] >= 3:
        df['Extracted_Campaign_Type'] = campaign_split[0]
        df['Extracted_Channel'] = campaign_split[1]
        df['Campaign_Quarter'] = campaign_split[2]
    else:
        df['Extracted_Campaign_Type'] = None
        df['Extracted_Channel'] = None
        df['Campaign_Quarter'] = None

# 4 & 5. Categorical Standardization & Extra Whitespace Trimming
categorical_cols = ['Marketing_Channel', 'Campaign_Type', 'Target_Audience']
for col in categorical_cols:
    if col in df.columns:
        df[col] = df[col].astype(str).str.replace(r'\s+', ' ', regex=True).str.strip().str.title()

# 6. Standardize Mixed Date & Timestamp Formats
if 'Launch_Date' in df.columns:
    df['Launch_Date'] = pd.to_datetime(df['Launch_Date'], errors='coerce').dt.strftime('%Y-%m-%d')
    
if 'Click_Timestamp' in df.columns:
    df['Click_Timestamp'] = pd.to_datetime(df['Click_Timestamp'], errors='coerce').dt.strftime('%Y-%m-%d %H:%M:%S')

# 7 & 8. Fix Numbers Stored as Text & Negative Numerical Values
numeric_cols = [
    'Ad_Spend_USD', 'Clicks', 'Impressions', 'Conversions', 
    'Revenue_Generated_USD', 'Time_On_Site_Seconds'
]

for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce').abs()

# 9. Handle Dummy / Placeholder Strings
placeholders = ['Unknown', 'N/A', '???', 'NULL']

if 'Promo_Code_Used' in df.columns:
    df['Promo_Code_Used'] = df['Promo_Code_Used'].replace(placeholders, 'No Promo')
    df['Promo_Code_Used'] = df['Promo_Code_Used'].fillna('No Promo')

if 'Attribution_Model' in df.columns:
    df['Attribution_Model'] = df['Attribution_Model'].replace(placeholders, 'Last Touch')
    df['Attribution_Model'] = df['Attribution_Model'].fillna('Last Touch')

# 10. Correct Typographical Errors in Lead_Stage
def clean_lead_stage(stage):
    if pd.isna(stage):
        return stage
    s = str(stage).upper().replace(' ', '').replace('.', '')
    if s in ['COLDLEAD', 'COLDLEADD']: return 'Cold Lead'
    if s in ['OPPORTUNITY', 'OPORTUNITY', 'OPPURTUNITY']: return 'Opportunity'
    if s in ['MQL']: return 'MQL'
    if s in ['SQL']: return 'SQL'
    if s in ['CONVERTEDCUSTOMER', 'CONVERTEDCUST', 'CONVERTEDCUSTMER']: return 'Converted Customer'
    if s in ['CHURNEDLEAD']: return 'Churned Lead'
    # Fallback to the original title case if no exact mapping is found
    return str(stage).strip().title()

if 'Lead_Stage' in df.columns:
    df['Lead_Stage'] = df['Lead_Stage'].apply(clean_lead_stage)

# 11. Impute Missing/Blank KPI Values
# Re-derive mathematically precise calculated columns (handling div by zero with np.where)

df['CTR_Pct'] = np.where(df['Impressions'] > 0, (df['Clicks'] / df['Impressions']) * 100, 0)
df['Conversion_Rate_Pct'] = np.where(df['Clicks'] > 0, (df['Conversions'] / df['Clicks']) * 100, 0)
df['Cost_Per_Click_CPC'] = np.where(df['Clicks'] > 0, df['Ad_Spend_USD'] / df['Clicks'], 0)
df['Cost_Per_Mille_CPM'] = np.where(df['Impressions'] > 0, (df['Ad_Spend_USD'] / df['Impressions']) * 1000, 0)
df['Cost_Per_Acquisition_CPA'] = np.where(df['Conversions'] > 0, df['Ad_Spend_USD'] / df['Conversions'], 0)
df['ROAS'] = np.where(df['Ad_Spend_USD'] > 0, df['Revenue_Generated_USD'] / df['Ad_Spend_USD'], 0)

# Fill missing values in secondary fields using column medians
secondary_fields = ['Predicted_Customer_LTV', 'Churn_Risk_Score', 'Customer_Satisfaction_Rating']
for col in secondary_fields:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
        median_val = df[col].median()
        df[col] = df[col].fillna(median_val)

# Save Outputs
try:
    df.to_csv(output_path, index=False)
    print(f"Data cleaning complete! File saved to {output_path}")
except PermissionError:
    fallback_path = output_path.replace('.csv', '_final.csv')
    df.to_csv(fallback_path, index=False)
    print(f"Permission denied for {output_path}. It might be open in another program.")
    print(f"Data cleaning complete! File saved to {fallback_path}")
