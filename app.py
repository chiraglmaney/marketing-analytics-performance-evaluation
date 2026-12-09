import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Marketing Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="st-"] {
    font-family: 'Inter', sans-serif;
}

.main .block-container {
    padding-top: 1.5rem;
    padding-bottom: 1rem;
    max-width: 1400px;
}

/* Dark glassmorphism cards */
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(22,27,34,0.95), rgba(13,17,23,0.9));
    border: 1px solid rgba(88,166,255,0.15);
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 4px 24px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.04);
    backdrop-filter: blur(12px);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(88,166,255,0.15), inset 0 1px 0 rgba(255,255,255,0.06);
}

div[data-testid="stMetric"] label {
    color: #8b949e !important;
    font-weight: 500;
    font-size: 0.8rem;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #e6edf3 !important;
    font-weight: 700;
    font-size: 1.6rem;
}

div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    font-weight: 600;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: rgba(22,27,34,0.6);
    border-radius: 12px;
    padding: 4px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 10px 24px;
    font-weight: 600;
    color: #8b949e;
    transition: all 0.2s ease;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #58a6ff22, #bc8cff22) !important;
    color: #58a6ff !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
    border-right: 1px solid rgba(88,166,255,0.1);
}

section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #e6edf3;
}

/* Headers */
h1, h2, h3 { color: #e6edf3 !important; }

/* Dividers */
hr { border-color: rgba(88,166,255,0.12) !important; }

/* Expander */
details {
    background: rgba(22,27,34,0.7) !important;
    border: 1px solid rgba(88,166,255,0.1) !important;
    border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)

# ─── Load Data ────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv('cleaned_marketing_data_production.csv')
    df['Launch_Date'] = pd.to_datetime(df['Launch_Date'], format='%Y-%m-%d', errors='coerce')
    return df

df = load_data()

# ─── Color Palette ────────────────────────────────────────────────────────────
COLORS = {
    'Linkedin Ads': '#58a6ff', 'Youtube Ads': '#bc8cff',
    'Meta Ads': '#3fb950', 'Affiliate Network': '#ffa657',
    'Newsletter': '#f0c040', 'Google Ads': '#ff7b72',
    'Tiktok Ads': '#f778ba',
}
PLOTLY_TEMPLATE = "plotly_dark"
BG_COLOR = "#0d1117"
PAPER_COLOR = "#0d1117"
GRID_COLOR = "#21262d"

def chart_layout(fig, title="", height=480):
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        title=dict(text=title, font=dict(size=18, color="#e6edf3", family="Inter")),
        paper_bgcolor=PAPER_COLOR,
        plot_bgcolor="#161b22",
        font=dict(family="Inter", color="#c9d1d9"),
        height=height,
        margin=dict(l=60, r=30, t=60, b=50),
        xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        legend=dict(bgcolor="rgba(22,27,34,0.8)", bordercolor="#30363d", borderwidth=1),
    )
    return fig

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Marketing Analytics")
    st.markdown("---")

    channels = st.multiselect(
        "🎯 Filter Channels",
        options=sorted(df['Marketing_Channel'].unique()),
        default=sorted(df['Marketing_Channel'].unique()),
    )

    states = st.multiselect(
        "📍 Filter States",
        options=sorted(df['State'].unique()),
        default=sorted(df['State'].unique()),
    )

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:#8b949e;font-size:0.75rem;'>"
        "Built with Streamlit + Plotly<br>"
        f"Dataset: {len(df):,} records · 7 channels · 8 states"
        "</div>", unsafe_allow_html=True
    )

# Apply filters
fdf = df[df['Marketing_Channel'].isin(channels) & df['State'].isin(states)]

if fdf.empty:
    st.warning("No records match the selected filters. Please select at least one channel and one state.")
    st.stop()

# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown(
    "<h1 style='text-align:center;background:linear-gradient(90deg,#58a6ff,#bc8cff);"
    "-webkit-background-clip:text;-webkit-text-fill-color:transparent;"
    "font-size:2.2rem;margin-bottom:0;'>Marketing Analytics Dashboard</h1>"
    "<p style='text-align:center;color:#8b949e;margin-top:4px;font-size:0.95rem;'>"
    "Executive Performance Overview · Channel Intelligence · Budget Optimization</p>",
    unsafe_allow_html=True
)
st.markdown("---")

# ─── KPI Row ──────────────────────────────────────────────────────────────────
total_spend = fdf['Ad_Spend_USD'].sum()
total_rev = fdf['Revenue_Generated_USD'].sum()
total_conv = fdf['Conversions'].sum()
overall_roas = total_rev / total_spend if total_spend > 0 else 0
overall_cpa = total_spend / total_conv if total_conv > 0 else 0
avg_ctr = fdf['CTR_Pct'].mean()

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Total Revenue", f"${total_rev/1e6:.1f}M")
k2.metric("Total Ad Spend", f"${total_spend/1e3:.0f}K")
k3.metric("Overall ROAS", f"{overall_roas:.1f}x")
k4.metric("Avg CPA", f"${overall_cpa:.2f}")
k5.metric("Conversions", f"{total_conv:,}")
k6.metric("Avg CTR", f"{avg_ctr:.1f}%")

st.markdown("")

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Channel Performance",
    "🗺️ Geographic Revenue",
    "🔄 Lead Funnel",
    "💡 Budget Optimizer",
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Channel Performance
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    ch = fdf.groupby('Marketing_Channel').agg(
        Spend=('Ad_Spend_USD', 'sum'),
        Revenue=('Revenue_Generated_USD', 'sum'),
        Conversions=('Conversions', 'sum'),
        Clicks=('Clicks', 'sum'),
        Impressions=('Impressions', 'sum'),
    ).reset_index()
    ch['ROAS'] = np.where(ch['Spend'] > 0, ch['Revenue'] / ch['Spend'], 0)
    ch['CPA'] = np.where(ch['Conversions'] > 0, ch['Spend'] / ch['Conversions'], 0)
    ch['CTR'] = np.where(ch['Impressions'] > 0, (ch['Clicks'] / ch['Impressions'] * 100), 0).round(2)
    ch = ch.sort_values('ROAS', ascending=True)

    c1, c2 = st.columns(2)

    with c1:
        fig = go.Figure(go.Bar(
            y=ch['Marketing_Channel'], x=ch['ROAS'],
            orientation='h',
            marker=dict(
                color=[COLORS.get(c, '#58a6ff') for c in ch['Marketing_Channel']],
                line=dict(color='#30363d', width=0.8),
            ),
            text=[f"{v:.1f}x" for v in ch['ROAS']],
            textposition='outside',
            textfont=dict(size=12, color='#e6edf3', family='Inter'),
        ))
        chart_layout(fig, "ROAS by Channel", 420)
        fig.update_xaxes(title_text="ROAS")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=ch['Marketing_Channel'], y=ch['Spend'],
            name='Ad Spend', marker_color='#ff7b72', opacity=0.85,
        ))
        fig.add_trace(go.Bar(
            x=ch['Marketing_Channel'], y=ch['Revenue'],
            name='Revenue', marker_color='#58a6ff', opacity=0.85,
        ))
        chart_layout(fig, "Spend vs Revenue by Channel", 420)
        fig.update_layout(barmode='group')
        fig.update_yaxes(title_text="USD")
        st.plotly_chart(fig, use_container_width=True)

    # Channel detail table
    with st.expander("📋 Full Channel Metrics Table"):
        display_ch = ch.sort_values('ROAS', ascending=False).copy()
        display_ch['Spend'] = display_ch['Spend'].apply(lambda x: f"${x:,.0f}")
        display_ch['Revenue'] = display_ch['Revenue'].apply(lambda x: f"${x:,.0f}")
        display_ch['ROAS'] = display_ch['ROAS'].apply(lambda x: f"{x:.1f}x")
        display_ch['CPA'] = display_ch['CPA'].apply(lambda x: f"${x:.2f}")
        display_ch['CTR'] = display_ch['CTR'].apply(lambda x: f"{x:.2f}%")
        display_ch['Conversions'] = display_ch['Conversions'].apply(lambda x: f"{x:,}")
        st.dataframe(display_ch[['Marketing_Channel', 'Spend', 'Revenue', 'ROAS', 'CPA', 'CTR', 'Conversions']],
                      use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Geographic Revenue
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    geo = fdf.groupby('State').agg(
        Revenue=('Revenue_Generated_USD', 'sum'),
        Spend=('Ad_Spend_USD', 'sum'),
        Conversions=('Conversions', 'sum'),
        Records=('Lead_ID', 'count'),
    ).reset_index()
    geo['ROAS'] = np.where(geo['Spend'] > 0, geo['Revenue'] / geo['Spend'], 0)
    geo = geo.sort_values('Revenue', ascending=False)

    g1, g2 = st.columns(2)

    with g1:
        fig = go.Figure(go.Bar(
            x=geo['State'], y=geo['Revenue'] / 1e6,
            marker=dict(
                color=geo['Revenue'],
                colorscale=[[0, '#161b22'], [0.3, '#58a6ff'], [0.7, '#bc8cff'], [1, '#f0c040']],
                line=dict(color='#30363d', width=0.8),
            ),
            text=[f"${v/1e6:.1f}M" for v in geo['Revenue']],
            textposition='outside',
            textfont=dict(size=11, color='#e6edf3'),
        ))
        chart_layout(fig, "Revenue by State ($M)", 440)
        fig.update_yaxes(title_text="Revenue ($M)")
        st.plotly_chart(fig, use_container_width=True)

    with g2:
        fig = go.Figure(go.Scatter(
            x=geo['Spend'] / 1e3, y=geo['Revenue'] / 1e6,
            mode='markers+text',
            text=geo['State'],
            textposition='top center',
            textfont=dict(size=10, color='#c9d1d9'),
            marker=dict(
                size=geo['Conversions'] / geo['Conversions'].max() * 50 + 15,
                color=geo['ROAS'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="ROAS"),
                line=dict(color='#30363d', width=1),
            ),
        ))
        chart_layout(fig, "Spend vs Revenue (Bubble = Conversions)", 440)
        fig.update_xaxes(title_text="Ad Spend ($K)")
        fig.update_yaxes(title_text="Revenue ($M)")
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("📋 State-Level Metrics Table"):
        dg = geo.copy()
        dg['Revenue'] = dg['Revenue'].apply(lambda x: f"${x:,.0f}")
        dg['Spend'] = dg['Spend'].apply(lambda x: f"${x:,.0f}")
        dg['ROAS'] = dg['ROAS'].apply(lambda x: f"{x:.1f}x")
        dg['Conversions'] = dg['Conversions'].apply(lambda x: f"{x:,}")
        st.dataframe(dg[['State', 'Revenue', 'Spend', 'ROAS', 'Conversions', 'Records']],
                      use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Lead Funnel
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    FUNNEL_ORDER = ['Cold Lead', 'MQL', 'SQL', 'Opportunity', 'Converted Customer', 'Churned Lead']
    funnel = fdf['Lead_Stage'].value_counts().reindex(FUNNEL_ORDER).fillna(0).astype(int)
    total = funnel.sum()

    f1, f2 = st.columns([3, 2])

    with f1:
        fig = go.Figure(go.Funnel(
            y=FUNNEL_ORDER[:5],
            x=[funnel[s] for s in FUNNEL_ORDER[:5]],
            textinfo="value+percent total",
            marker=dict(color=['#58a6ff', '#bc8cff', '#3fb950', '#f0c040', '#ff7b72']),
            connector=dict(line=dict(color="#30363d", width=1.5)),
            textfont=dict(size=13, color='#e6edf3'),
        ))
        chart_layout(fig, "Lead Conversion Funnel", 440)
        st.plotly_chart(fig, use_container_width=True)

    with f2:
        fig = go.Figure(go.Pie(
            labels=FUNNEL_ORDER,
            values=[funnel[s] for s in FUNNEL_ORDER],
            hole=0.55,
            marker=dict(
                colors=['#58a6ff', '#bc8cff', '#3fb950', '#f0c040', '#ff7b72', '#f778ba'],
                line=dict(color='#0d1117', width=2),
            ),
            textinfo='label+percent',
            textfont=dict(size=11, color='#e6edf3'),
        ))
        chart_layout(fig, "Stage Distribution", 440)
        fig.update_layout(
            annotations=[dict(text=f"{total:,}<br>Leads", x=0.5, y=0.5,
                               font=dict(size=18, color='#e6edf3', family='Inter'),
                               showarrow=False)]
        )
        st.plotly_chart(fig, use_container_width=True)

    # Stage metrics
    s1, s2, s3, s4 = st.columns(4)
    conv_rate = (funnel['Converted Customer'] / funnel['Cold Lead'] * 100) if funnel['Cold Lead'] > 0 else 0
    churn_rate = (funnel['Churned Lead'] / total * 100) if total > 0 else 0
    s1.metric("Cold Leads", f"{funnel['Cold Lead']:,}")
    s2.metric("Converted", f"{funnel['Converted Customer']:,}")
    s3.metric("Conversion Rate", f"{conv_rate:.1f}%")
    s4.metric("Churn Rate", f"{churn_rate:.1f}%", delta=f"-{churn_rate:.1f}%", delta_color="inverse")

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Budget Optimizer
# ═══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("### 💡 Budget Reallocation Simulator")
    st.markdown(
        "<p style='color:#8b949e;'>Simulate shifting ad spend from low-ROAS channels "
        "(Google Ads, TikTok Ads) to high-ROAS channels (LinkedIn Ads, YouTube Ads) "
        "and high-yield states (California, Washington).</p>",
        unsafe_allow_html=True
    )

    o1, o2 = st.columns([1, 2])

    with o1:
        shift_pct = st.slider("Budget Shift %", 5, 40, 20, 1,
                               help="% of spend to reallocate from low-ROAS to high-ROAS channels")
        channel_alloc = st.slider("Channel vs State Split", 40, 80, 60, 5,
                                   help="% allocated to high-ROAS channels (remainder to high-yield states)")

    # Compute optimization
    ch_all = df.groupby('Marketing_Channel').agg(
        Spend=('Ad_Spend_USD', 'sum'),
        Revenue=('Revenue_Generated_USD', 'sum'),
        Conv=('Conversions', 'sum'),
    ).reset_index()
    ch_all['ROAS'] = ch_all['Revenue'] / ch_all['Spend']
    ch_all['CPA'] = ch_all['Spend'] / ch_all['Conv']
    ch_d = ch_all.set_index('Marketing_Channel').to_dict('index')

    st_all = df.groupby('State').agg(
        Spend=('Ad_Spend_USD', 'sum'),
        Revenue=('Revenue_Generated_USD', 'sum'),
    ).reset_index()
    st_all['ROAS'] = st_all['Revenue'] / st_all['Spend']
    st_d = st_all.set_index('State').to_dict('index')

    low = ['Google Ads', 'Tiktok Ads']
    high = ['Linkedin Ads', 'Youtube Ads']
    high_states = ['California', 'Washington']

    cur_spend = ch_all['Spend'].sum()
    cur_rev = ch_all['Revenue'].sum()
    cur_conv = ch_all['Conv'].sum()
    cur_roas = cur_rev / cur_spend
    cur_cpa = cur_spend / cur_conv

    shift = shift_pct / 100
    freed = sum(ch_d[c]['Spend'] * shift for c in low)
    lost_rev = sum(ch_d[c]['Revenue'] * shift for c in low)
    lost_conv = sum(ch_d[c]['Conv'] * shift for c in low)

    alloc_ch = freed * (channel_alloc / 100)
    alloc_st = freed * (1 - channel_alloc / 100)

    avg_high_roas = np.mean([ch_d[c]['ROAS'] for c in high])
    avg_state_roas = np.mean([st_d[s]['ROAS'] for s in high_states])
    avg_high_cpa = np.mean([ch_d[c]['CPA'] for c in high])

    gained_rev = alloc_ch * avg_high_roas + alloc_st * avg_state_roas
    gained_conv = (alloc_ch + alloc_st) / avg_high_cpa

    new_rev = cur_rev - lost_rev + gained_rev
    new_conv = cur_conv - lost_conv + gained_conv
    new_roas = new_rev / cur_spend
    new_cpa = cur_spend / new_conv
    incr_rev = new_rev - cur_rev
    cpa_delta = cur_cpa - new_cpa

    with o2:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Incremental Revenue", f"+${incr_rev/1e6:.2f}M",
                   delta=f"+{incr_rev/cur_rev*100:.2f}%")
        m2.metric("New ROAS", f"{new_roas:.1f}x",
                   delta=f"+{new_roas - cur_roas:.1f}x")
        m3.metric("New CPA", f"${new_cpa:.3f}",
                   delta=f"-${cpa_delta:.4f}", delta_color="inverse")
        m4.metric("Budget Shifted", f"${freed:,.0f}",
                   delta=f"{shift_pct}% realloc")

    # Simulation curve
    shifts = list(range(5, 41))
    sim_rev, sim_cpa_pct = [], []
    for s in shifts:
        sf = s / 100
        f = sum(ch_d[c]['Spend'] * sf for c in low)
        lr = sum(ch_d[c]['Revenue'] * sf for c in low)
        lc = sum(ch_d[c]['Conv'] * sf for c in low)
        ac = f * (channel_alloc / 100)
        as_ = f * (1 - channel_alloc / 100)
        gr = ac * avg_high_roas + as_ * avg_state_roas
        gc = (ac + as_) / avg_high_cpa
        nr = cur_rev - lr + gr
        nc = cur_conv - lc + gc
        sim_rev.append((nr - cur_rev) / 1e6)
        sim_cpa_pct.append((cur_cpa - cur_spend / nc) / cur_cpa * 100)

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(
        x=shifts, y=sim_rev, name="Incremental Revenue ($M)",
        marker_color='#58a6ff', opacity=0.8,
    ), secondary_y=False)
    fig.add_trace(go.Scatter(
        x=shifts, y=sim_cpa_pct, name="CPA Reduction (%)",
        mode='lines+markers', line=dict(color='#ff7b72', width=2.5),
        marker=dict(size=6, color='#ff7b72'),
    ), secondary_y=True)
    chart_layout(fig, "Optimization Curve — Revenue Gain & CPA Reduction vs Shift %", 420)
    fig.update_yaxes(title_text="Incremental Revenue ($M)", secondary_y=False)
    fig.update_yaxes(title_text="CPA Reduction (%)", secondary_y=True)
    fig.update_xaxes(title_text="Budget Shift (%)")
    # Add vertical line at selected shift
    fig.add_vline(x=shift_pct, line_dash="dash", line_color="#f0c040", line_width=1.5,
                  annotation_text=f"Selected: {shift_pct}%",
                  annotation_font_color="#f0c040")
    st.plotly_chart(fig, use_container_width=True)

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#484f58;font-size:0.78rem;'>"
    "Marketing Analytics Dashboard · Data Source: cleaned_marketing_data_production.csv · "
    f"{len(df):,} records analysed"
    "</div>",
    unsafe_allow_html=True
)
