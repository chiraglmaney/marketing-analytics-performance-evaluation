"""
=============================================================================
  MARKETING ANALYTICS — EXECUTIVE EVALUATION & PUBLICATION-GRADE CHARTS
  Lead Business Analytics Consultant Deliverable
  Data Source: cleaned_marketing_data_production.csv (6,500 records · 7 channels · 8 states)
=============================================================================
"""

import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for file saving
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import FancyBboxPatch
import matplotlib.patheffects as pe
import warnings, textwrap

warnings.filterwarnings('ignore')

# ─── Global Style ─────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family':        'Segoe UI',
    'font.size':          11,
    'axes.titlesize':     16,
    'axes.titleweight':   'bold',
    'axes.labelsize':     12,
    'axes.edgecolor':     '#2d2d2d',
    'axes.linewidth':     0.6,
    'figure.facecolor':   '#0d1117',
    'axes.facecolor':     '#161b22',
    'text.color':         '#e6edf3',
    'axes.labelcolor':    '#c9d1d9',
    'xtick.color':        '#8b949e',
    'ytick.color':        '#8b949e',
    'grid.color':         '#21262d',
    'grid.linestyle':     '--',
    'grid.alpha':         0.5,
    'savefig.dpi':        300,
    'savefig.bbox':       'tight',
    'savefig.facecolor':  '#0d1117',
    'savefig.pad_inches': 0.4,
})

# ─── Colour Palettes ─────────────────────────────────────────────────────────
ACCENT   = '#58a6ff'
GOLD     = '#f0c040'
CORAL    = '#ff7b72'
MINT     = '#3fb950'
PURPLE   = '#bc8cff'
TEAL     = '#39d2c0'
PINK     = '#f778ba'
ORANGE   = '#ffa657'

CHANNEL_COLORS = {
    'Linkedin Ads':      '#58a6ff',
    'Youtube Ads':       '#bc8cff',
    'Meta Ads':          '#3fb950',
    'Affiliate Network': '#ffa657',
    'Newsletter':        '#f0c040',
    'Google Ads':        '#ff7b72',
    'Tiktok Ads':        '#f778ba',
}

STATE_COLORS = ['#58a6ff', '#bc8cff', '#3fb950', '#ffa657', '#f0c040',
                '#ff7b72', '#f778ba', '#39d2c0']

FUNNEL_COLORS = ['#58a6ff', '#bc8cff', '#3fb950', '#f0c040', '#ff7b72', '#f778ba']

# ─── Load Data ────────────────────────────────────────────────────────────────
DATA_PATH = 'cleaned_marketing_data_production.csv'
df = pd.read_csv(DATA_PATH)

print("=" * 80)
print("  MARKETING ANALYTICS — EXECUTIVE SUMMARY")
print("  Dataset: {} records · {} features".format(len(df), df.shape[1]))
print("=" * 80)

# ===========================================================================
# CHART 1 — Channel Performance Benchmarking (ROAS)
# ===========================================================================
channel = df.groupby('Marketing_Channel').agg(
    Total_Spend  = ('Ad_Spend_USD',           'sum'),
    Total_Revenue= ('Revenue_Generated_USD',  'sum'),
    Total_Conv   = ('Conversions',            'sum'),
).reset_index()

channel['ROAS'] = channel['Total_Revenue'] / channel['Total_Spend']
channel['CPA']  = channel['Total_Spend']    / channel['Total_Conv']
channel = channel.sort_values('ROAS', ascending=False).reset_index(drop=True)

print("\n┌──────────────────────────────────────────────────────────────────┐")
print("│  1.  CHANNEL PERFORMANCE BENCHMARKING                           │")
print("├──────────────────────────────────────────────────────────────────┤")
print(f"│  {'Channel':<22} {'Spend':>12}  {'Revenue':>14}  {'ROAS':>8}  {'CPA':>9} │")
print("├──────────────────────────────────────────────────────────────────┤")
for _, r in channel.iterrows():
    print(f"│  {r['Marketing_Channel']:<22} ${r['Total_Spend']:>11,.0f}  ${r['Total_Revenue']:>13,.0f}  {r['ROAS']:>7.1f}x  ${r['CPA']:>8,.2f} │")
print("└──────────────────────────────────────────────────────────────────┘")

# --- Chart 1 ---
fig, ax = plt.subplots(figsize=(12, 6.5))

bars = ax.barh(
    channel['Marketing_Channel'][::-1],
    channel['ROAS'][::-1],
    color=[CHANNEL_COLORS.get(c, ACCENT) for c in channel['Marketing_Channel'][::-1]],
    edgecolor='#30363d',
    linewidth=0.6,
    height=0.55,
    zorder=3,
)

# Gradient overlay glow effect
for bar in bars:
    bar.set_alpha(0.92)

# Value labels + highlight annotations
for i, (idx, r) in enumerate(channel[::-1].iterrows()):
    x_val = r['ROAS']
    label = f"  {x_val:.1f}x"
    ax.text(x_val + 1.5, i, label, va='center', fontsize=11, fontweight='bold',
            color='#e6edf3',
            path_effects=[pe.withStroke(linewidth=2, foreground='#0d1117')])

# Highlight annotations for top 2
top1 = channel.iloc[0]
top2 = channel.iloc[1]
ax.annotate(
    f"★ Top ROAS: {top1['ROAS']:.1f}x",
    xy=(top1['ROAS'], len(channel) - 1), xycoords='data',
    xytext=(top1['ROAS'] + 18, len(channel) - 1 + 0.35),
    fontsize=10, fontweight='bold', color=GOLD,
    arrowprops=dict(arrowstyle='->', color=GOLD, lw=1.2),
    path_effects=[pe.withStroke(linewidth=2, foreground='#0d1117')],
)

ax.set_xlabel('Return on Ad Spend (ROAS)', fontsize=12, fontweight='bold')
ax.set_title('Channel Performance Benchmarking — ROAS by Marketing Channel',
             fontsize=15, fontweight='bold', color='#e6edf3', pad=16)
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter('%.0fx'))
ax.grid(axis='x', zorder=0)
ax.set_xlim(0, channel['ROAS'].max() * 1.25)

# Subtitle
fig.text(0.5, 0.01,
         f"LinkedIn Ads leads at {top1['ROAS']:.1f}x ROAS  •  Google Ads at {channel[channel['Marketing_Channel']=='Google Ads']['ROAS'].values[0]:.1f}x  •  7 channels evaluated",
         ha='center', fontsize=9.5, color='#8b949e', style='italic')

plt.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig('chart1_channel_roas.png')
plt.close(fig)
print("\n  ✔ Saved: chart1_channel_roas.png (300 DPI)")

# ===========================================================================
# CHART 2 — Geographic Revenue Breakdown
# ===========================================================================
state = df.groupby('State').agg(
    Total_Revenue = ('Revenue_Generated_USD', 'sum'),
    Total_Spend   = ('Ad_Spend_USD',          'sum'),
    Records       = ('Lead_ID',               'count'),
).reset_index()

state['ROAS'] = state['Total_Revenue'] / state['Total_Spend']
state = state.sort_values('Total_Revenue', ascending=False).reset_index(drop=True)

print("\n┌──────────────────────────────────────────────────────────────────┐")
print("│  2.  GEOGRAPHIC REVENUE BREAKDOWN                               │")
print("├──────────────────────────────────────────────────────────────────┤")
print(f"│  {'State':<18} {'Revenue':>14}  {'Spend':>12}  {'ROAS':>8}  {'Records':>8} │")
print("├──────────────────────────────────────────────────────────────────┤")
for _, r in state.iterrows():
    print(f"│  {r['State']:<18} ${r['Total_Revenue']:>13,.0f}  ${r['Total_Spend']:>11,.0f}  {r['ROAS']:>7.1f}x  {r['Records']:>8,} │")
print("└──────────────────────────────────────────────────────────────────┘")

# --- Chart 2 ---
fig, ax = plt.subplots(figsize=(13, 6.5))

bars = ax.bar(
    state['State'], state['Total_Revenue'] / 1e6,
    color=STATE_COLORS[:len(state)],
    edgecolor='#30363d',
    linewidth=0.6,
    width=0.6,
    zorder=3,
    alpha=0.92,
)

# Value labels on top
for bar, (_, r) in zip(bars, state.iterrows()):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, height + 0.6,
            f'${height:.1f}M',
            ha='center', va='bottom', fontsize=10.5, fontweight='bold',
            color='#e6edf3',
            path_effects=[pe.withStroke(linewidth=2, foreground='#0d1117')])
    # ROAS label below the value
    ax.text(bar.get_x() + bar.get_width() / 2, height - 1.8,
            f'ROAS {r["ROAS"]:.0f}x',
            ha='center', va='top', fontsize=8.5, fontweight='semibold',
            color='#0d1117',
            path_effects=[pe.withStroke(linewidth=1.5, foreground='#ffffff40')])

ax.set_ylabel('Gross Revenue (USD Millions)', fontsize=12, fontweight='bold')
ax.set_title('Geographic Revenue Breakdown — Revenue by State',
             fontsize=15, fontweight='bold', color='#e6edf3', pad=16)
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('$%.0fM'))
ax.grid(axis='y', zorder=0)
ax.set_ylim(0, state['Total_Revenue'].max() / 1e6 * 1.18)

# Rotate x-tick labels for readability
plt.xticks(rotation=25, ha='right', fontsize=10)

fig.text(0.5, 0.01,
         f"California leads at ${state.iloc[0]['Total_Revenue']/1e6:.1f}M  •  Texas at ${state.iloc[1]['Total_Revenue']/1e6:.1f}M  •  8 states analysed",
         ha='center', fontsize=9.5, color='#8b949e', style='italic')

plt.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig('chart2_state_revenue.png')
plt.close(fig)
print("  ✔ Saved: chart2_state_revenue.png (300 DPI)")

# ===========================================================================
# CHART 3 — Lead Funnel Velocity Analysis
# ===========================================================================
FUNNEL_ORDER = ['Cold Lead', 'MQL', 'SQL', 'Opportunity', 'Converted Customer', 'Churned Lead']
funnel = df['Lead_Stage'].value_counts().reindex(FUNNEL_ORDER).fillna(0).astype(int)

print("\n┌──────────────────────────────────────────────────────────────────┐")
print("│  3.  LEAD FUNNEL VELOCITY ANALYSIS                              │")
print("├──────────────────────────────────────────────────────────────────┤")
print(f"│  {'Stage':<24} {'Count':>8}  {'% of Total':>10}  {'Visual':>16} │")
print("├──────────────────────────────────────────────────────────────────┤")
total_leads = funnel.sum()
for stage, count in funnel.items():
    pct = count / total_leads * 100
    bar_vis = '█' * int(pct / 2)
    print(f"│  {stage:<24} {count:>8,}  {pct:>9.1f}%  {bar_vis:<16} │")
print(f"├──────────────────────────────────────────────────────────────────┤")
print(f"│  {'TOTAL':<24} {total_leads:>8,}  {'100.0':>9}%                  │")
print("└──────────────────────────────────────────────────────────────────┘")

# --- Chart 3: Horizontal Funnel ---
fig, ax = plt.subplots(figsize=(12, 7))

# Build a horizontal funnel with decreasing widths (except Churned)
funnel_stages = FUNNEL_ORDER[:5]  # exclude Churned for the main funnel
funnel_counts = [funnel[s] for s in funnel_stages]
churned_count = funnel['Churned Lead']

y_positions = np.arange(len(funnel_stages))[::-1]
max_width = max(funnel_counts)

# Scale widths proportionally
widths = [c / max_width for c in funnel_counts]

for i, (stage, count, w) in enumerate(zip(funnel_stages, funnel_counts, widths)):
    y = y_positions[i]
    color = FUNNEL_COLORS[i]
    bar_width = w * 0.85 + 0.15  # minimum visible width

    bar = ax.barh(y, count, height=0.65, color=color, edgecolor='#30363d',
                  linewidth=0.8, alpha=0.90, zorder=3)

    # Label inside bar
    pct = count / total_leads * 100
    ax.text(count / 2, y, f'{stage}\n{count:,}  ({pct:.1f}%)',
            ha='center', va='center', fontsize=10, fontweight='bold',
            color='#ffffff',
            path_effects=[pe.withStroke(linewidth=2.5, foreground='#00000088')])

# Add Churned Lead as a separate "leaked" bar with distinct styling
churned_pct = churned_count / total_leads * 100
y_churned = -1
ax.barh(y_churned, churned_count, height=0.65, color=FUNNEL_COLORS[5],
        edgecolor='#ff7b72', linewidth=1.2, alpha=0.75, zorder=3,
        hatch='///')
ax.text(churned_count / 2, y_churned,
        f'Churned Lead\n{churned_count:,}  ({churned_pct:.1f}%)',
        ha='center', va='center', fontsize=10, fontweight='bold',
        color='#ffffff',
        path_effects=[pe.withStroke(linewidth=2.5, foreground='#00000088')])

# Arrow connectors between stages
for i in range(len(funnel_stages) - 1):
    y_start = y_positions[i] - 0.35
    y_end   = y_positions[i+1] + 0.35
    ax.annotate('', xy=(funnel_counts[i+1] * 0.5, y_end),
                xytext=(funnel_counts[i] * 0.5, y_start),
                arrowprops=dict(arrowstyle='->', color='#8b949e',
                                lw=1.2, connectionstyle='arc3,rad=0'))

ax.set_yticks([])
ax.set_xlabel('Lead Count', fontsize=12, fontweight='bold')
ax.set_title('Lead Funnel Velocity Analysis — Conversion Stage Distribution',
             fontsize=15, fontweight='bold', color='#e6edf3', pad=16)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{int(x):,}'))
ax.grid(axis='x', zorder=0)
ax.set_ylim(-1.8, len(funnel_stages) - 0.3)

# Conversion funnel annotation
conv_rate = funnel['Converted Customer'] / funnel['Cold Lead'] * 100
fig.text(0.5, 0.01,
         f"Cold Lead → Converted Customer rate: {conv_rate:.1f}%  •  Churned: {churned_pct:.1f}% of pipeline  •  Total leads: {total_leads:,}",
         ha='center', fontsize=9.5, color='#8b949e', style='italic')

plt.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig('chart3_lead_funnel.png')
plt.close(fig)
print("  ✔ Saved: chart3_lead_funnel.png (300 DPI)")

# ===========================================================================
# CHART 4 — Budget Reallocation Optimization Model
# ===========================================================================
print("\n┌──────────────────────────────────────────────────────────────────┐")
print("│  4.  BUDGET REALLOCATION OPTIMIZATION MODEL                     │")
print("├──────────────────────────────────────────────────────────────────┤")

# Current baseline
current_total_spend   = channel['Total_Spend'].sum()
current_total_revenue = channel['Total_Revenue'].sum()
current_total_conv    = channel['Total_Conv'].sum()
current_overall_roas  = current_total_revenue / current_total_spend
current_overall_cpa   = current_total_spend / current_total_conv

print(f"│  Current Total Spend:     ${current_total_spend:>14,.2f}              │")
print(f"│  Current Total Revenue:   ${current_total_revenue:>14,.2f}              │")
print(f"│  Current Overall ROAS:    {current_overall_roas:>14.1f}x               │")
print(f"│  Current Overall CPA:     ${current_overall_cpa:>14.2f}              │")
print("├──────────────────────────────────────────────────────────────────┤")

# Low-ROAS sources (shift away from)
low_roas_channels  = ['Google Ads', 'Tiktok Ads']
# High-ROAS targets (shift toward)
high_roas_channels = ['Linkedin Ads', 'Youtube Ads']

# Get per-channel metrics
ch_dict = channel.set_index('Marketing_Channel').to_dict('index')

# State-level data for high-yield targeting
state_dict = state.set_index('State').to_dict('index')

# Simulation across shift percentages
shift_pcts = [0.15, 0.17, 0.20, 0.22, 0.25]
results = []

for shift in shift_pcts:
    # Calculate budget freed from low-ROAS channels
    budget_freed = sum(ch_dict[c]['Total_Spend'] * shift for c in low_roas_channels)

    # Lost revenue/conversions from low-ROAS channels (proportional reduction)
    lost_revenue = sum(ch_dict[c]['Total_Revenue'] * shift for c in low_roas_channels)
    lost_conv    = sum(ch_dict[c]['Total_Conv']    * shift for c in low_roas_channels)

    # Allocate freed budget: 60% to high-ROAS channels, 40% to high-yield states
    alloc_channel = budget_freed * 0.60
    alloc_state   = budget_freed * 0.40

    # Revenue gained from high-ROAS channels (use their marginal ROAS)
    avg_high_roas = np.mean([ch_dict[c]['ROAS'] for c in high_roas_channels])
    gained_revenue_channel = alloc_channel * avg_high_roas

    # Revenue from high-yield states (California, Washington) — use state ROAS
    high_yield_states = ['California', 'Washington']
    avg_state_roas = np.mean([state_dict[s]['ROAS'] for s in high_yield_states])
    gained_revenue_state = alloc_state * avg_state_roas

    total_gained_revenue = gained_revenue_channel + gained_revenue_state

    # Estimated gained conversions (proportional to revenue/CPA ratio)
    avg_high_cpa = np.mean([ch_dict[c]['CPA'] for c in high_roas_channels])
    gained_conv = alloc_channel / avg_high_cpa + alloc_state / avg_high_cpa

    # New totals
    new_revenue = current_total_revenue - lost_revenue + total_gained_revenue
    new_conv    = current_total_conv    - lost_conv    + gained_conv
    new_roas    = new_revenue / current_total_spend  # spend stays constant (reallocation)
    new_cpa     = current_total_spend / new_conv

    incr_revenue = new_revenue - current_total_revenue
    cpa_reduction = current_overall_cpa - new_cpa
    cpa_reduction_pct = cpa_reduction / current_overall_cpa * 100

    results.append({
        'Shift_%':          shift * 100,
        'Budget_Freed':     budget_freed,
        'Lost_Revenue':     lost_revenue,
        'Gained_Revenue':   total_gained_revenue,
        'Incr_Revenue':     incr_revenue,
        'New_ROAS':         new_roas,
        'New_CPA':          new_cpa,
        'CPA_Reduction':    cpa_reduction,
        'CPA_Reduction_%':  cpa_reduction_pct,
    })

res_df = pd.DataFrame(results)

print(f"│  {'Shift%':>7}  {'Budget Freed':>14}  {'Incr Revenue':>14}  {'New ROAS':>9}  {'CPA Δ':>10} │")
print("├──────────────────────────────────────────────────────────────────┤")
for _, r in res_df.iterrows():
    print(f"│  {r['Shift_%']:>6.0f}%  ${r['Budget_Freed']:>13,.0f}  ${r['Incr_Revenue']:>13,.0f}  {r['New_ROAS']:>8.1f}x  -${r['CPA_Reduction']:>8.2f} │")
print("└──────────────────────────────────────────────────────────────────┘")

# --- Chart 4: Dual-Axis Optimization Curve ---
fig, ax1 = plt.subplots(figsize=(12, 6.5))

x = res_df['Shift_%']
y_rev = res_df['Incr_Revenue'] / 1e6

# Incremental Revenue bars
bars = ax1.bar(x, y_rev, width=1.8, color=ACCENT, edgecolor='#30363d',
               linewidth=0.8, alpha=0.88, zorder=3, label='Incremental Revenue ($M)')

for bar, val, roas in zip(bars, y_rev, res_df['New_ROAS']):
    ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15,
             f'+${val:.1f}M\n{roas:.1f}x ROAS',
             ha='center', va='bottom', fontsize=9.5, fontweight='bold',
             color=ACCENT,
             path_effects=[pe.withStroke(linewidth=2, foreground='#0d1117')])

ax1.set_xlabel('Budget Shift from Low-ROAS Channels (%)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Incremental Revenue (USD Millions)', fontsize=12, fontweight='bold', color=ACCENT)
ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter('+$%.1fM'))
ax1.set_ylim(0, y_rev.max() * 1.45)
ax1.grid(axis='y', zorder=0)

# CPA Reduction line on secondary axis
ax2 = ax1.twinx()
y_cpa = res_df['CPA_Reduction_%']
line = ax2.plot(x, y_cpa, color=CORAL, marker='D', markersize=8, linewidth=2.5,
                label='CPA Reduction (%)', zorder=4,
                path_effects=[pe.withStroke(linewidth=4, foreground='#0d1117')])

for xi, yi in zip(x, y_cpa):
    ax2.text(xi, yi + 0.6, f'-{yi:.1f}%', ha='center', fontsize=9.5, fontweight='bold',
             color=CORAL,
             path_effects=[pe.withStroke(linewidth=2, foreground='#0d1117')])

ax2.set_ylabel('CPA Reduction (%)', fontsize=12, fontweight='bold', color=CORAL)
ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter('-%.1f%%'))
ax2.set_ylim(0, y_cpa.max() * 1.5)

ax1.set_title('Budget Reallocation Optimization Model\nShifting Spend from Google/TikTok Ads → LinkedIn/YouTube Ads + CA/WA',
              fontsize=14, fontweight='bold', color='#e6edf3', pad=16)

# Combined legend
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left',
           fontsize=9.5, facecolor='#21262d', edgecolor='#30363d',
           labelcolor='#e6edf3')

# Optimal shift annotation
best = res_df.iloc[-1]
fig.text(0.5, 0.01,
         f"Optimal 25% shift yields +${best['Incr_Revenue']/1e6:.1f}M incremental revenue  •  "
         f"CPA drops {best['CPA_Reduction_%']:.1f}%  •  New ROAS: {best['New_ROAS']:.1f}x",
         ha='center', fontsize=9.5, color='#8b949e', style='italic')

plt.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig('chart4_budget_optimization.png')
plt.close(fig)
print("  ✔ Saved: chart4_budget_optimization.png (300 DPI)")

# ===========================================================================
# EXECUTIVE SUMMARY
# ===========================================================================
print("\n" + "=" * 80)
print("  EXECUTIVE SUMMARY — KEY FINDINGS")
print("=" * 80)

print(f"""
  ► CHANNEL PERFORMANCE
    • LinkedIn Ads delivers the highest ROAS at {ch_dict['Linkedin Ads']['ROAS']:.1f}x
      (CPA: ${ch_dict['Linkedin Ads']['CPA']:.2f})
    • Google Ads follows at {ch_dict['Google Ads']['ROAS']:.1f}x but with higher CPA
      (${ch_dict['Google Ads']['CPA']:.2f})
    • TikTok Ads shows the lowest efficiency among paid channels

  ► GEOGRAPHIC INSIGHTS
    • California dominates with ${state_dict['California']['Total_Revenue']/1e6:.1f}M revenue
      (ROAS: {state_dict['California']['ROAS']:.0f}x)
    • Texas at ${state_dict['Texas']['Total_Revenue']/1e6:.1f}M revenue
      (ROAS: {state_dict['Texas']['ROAS']:.0f}x)
    • Washington shows strong ROAS efficiency: {state_dict['Washington']['ROAS']:.0f}x

  ► LEAD FUNNEL
    • {funnel['Cold Lead']:,} cold leads entering the pipeline
    • {funnel['Converted Customer']:,} converted customers
      ({funnel['Converted Customer']/funnel['Cold Lead']*100:.1f}% cold-to-conversion rate)
    • {funnel['Churned Lead']:,} churned leads
      ({funnel['Churned Lead']/total_leads*100:.1f}% churn rate — requires attention)

  ► BUDGET OPTIMIZATION RECOMMENDATION
    • Reallocating 25% of Google/TikTok Ad spend to LinkedIn/YouTube Ads
      + high-yield states (CA, WA) would generate:
        ─ +${best['Incr_Revenue']/1e6:.1f}M incremental revenue
        ─ {best['CPA_Reduction_%']:.1f}% CPA reduction
        ─ New portfolio ROAS: {best['New_ROAS']:.1f}x (up from {current_overall_roas:.1f}x)

  ► FILES GENERATED
    • chart1_channel_roas.png        — Channel ROAS benchmarking
    • chart2_state_revenue.png       — State-level revenue breakdown
    • chart3_lead_funnel.png         — Lead funnel distribution
    • chart4_budget_optimization.png — Budget reallocation model
""")
print("=" * 80)
print("  Analysis complete. All charts saved at 300 DPI.")
print("=" * 80)
