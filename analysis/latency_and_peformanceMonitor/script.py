import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import io

# Set up plot style
plt.style.use('seaborn-v0_8-whitegrid')

# CSV Data
csv_data = """Name,Latency_text,llama3.1_empathy,llama3.1_surprise,llama3.1_engagement,gpt4o_empathy,gpt4o_surprise,gpt4o_engagement,,
Illumulus_2024,12.5,2.12 ± 0.73,2.24 ± 0.72,2.44 ± 0.58,2.2 ± 0.5,1.92 ± 0.57,2.6 ± 0.5,,
Only_agents (9 agents),137.43,2.1 ± 0.77,2.28 ± 0.70,2.45 ± 0.57,2.2 ± 0.48,1.9 ± 0.55,2.53 ± 0.51,,"""

# --- Load and process data ---
df = pd.read_csv(io.StringIO(csv_data))
df = df.dropna(axis=1, how='all')
df['Latency_text'] = pd.to_numeric(df['Latency_text'])

def parse_mean_std(value_str):
    if isinstance(value_str, str) and '±' in value_str:
        parts = value_str.split('±')
        return float(parts[0].strip()), float(parts[1].strip())
    try:
        return float(value_str), 0.0
    except (ValueError, TypeError):
        return np.nan, np.nan

# Define metrics
metric_columns_config = {
    'llama3.1': ['empathy', 'surprise', 'engagement'],
    'gpt4o': ['empathy', 'surprise', 'engagement']
}

# Parse metrics into long format
parsed_rows = []
for _, row in df.iterrows():
    for model, metrics in metric_columns_config.items():
        for metric in metrics:
            col = f"{model}_{metric}"
            if col in df.columns:
                mean, std = parse_mean_std(row[col])
                parsed_rows.append({
                    'Name': row['Name'],
                    'Model': model,
                    'Metric': metric.capitalize(),
                    'Mean': mean,
                    'StdDev': std
                })

plot_df = pd.DataFrame(parsed_rows)

# Sort systems by latency
sorted_names = df.sort_values('Latency_text')['Name'].tolist()
plot_df['Name'] = pd.Categorical(plot_df['Name'], categories=sorted_names, ordered=True)

# --- Plot Latency ---
latency_data = df[['Name', 'Latency_text']].copy()
latency_data['Name'] = pd.Categorical(latency_data['Name'], categories=sorted_names, ordered=True)
latency_data.sort_values('Name', inplace=True)

plt.figure(figsize=(8, 6))
colors = ['#0072B2', '#D55E00']  # Colorblind-friendly
bars = plt.bar(latency_data['Name'], latency_data['Latency_text'], color=colors)

plt.title('Latency Comparison', fontsize=16, fontweight='bold')
plt.ylabel('Latency (s)', fontsize=13)
plt.xticks(rotation=10, ha='right', fontsize=11)
plt.yticks(fontsize=11)
plt.grid(True, axis='y', linestyle='--', alpha=0.7)
for bar in bars:
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, height + 1, f'{height:.2f}', ha='center', va='bottom', fontsize=10)
plt.tight_layout()
plt.show()

# --- Plot Metric Scores ---
metrics = plot_df['Metric'].unique()
systems = plot_df['Name'].cat.categories.tolist()
models = plot_df['Model'].unique()
model_colors = {'llama3.1': '#0072B2', 'gpt4o': '#D55E00'}

bar_width = 0.35
x = np.arange(len(systems))

fig, axes = plt.subplots(1, len(metrics), figsize=(7 * len(metrics), 7), sharey=True)
if len(metrics) == 1:
    axes = [axes]

common_ylim = (
    1.5,
    max(plot_df['Mean'] + plot_df['StdDev']) + 0.3
)

for i, metric in enumerate(metrics):
    ax = axes[i]
    for j, model in enumerate(models):
        data = plot_df[(plot_df['Metric'] == metric) & (plot_df['Model'] == model)]
        data = data.set_index('Name').reindex(systems)
        means = data['Mean']
        stds = data['StdDev']
        offset = (j - 0.5) * bar_width
        pos = x + offset
        bars = ax.bar(pos, means, width=bar_width, label=model, color=model_colors[model],
                      yerr=stds, capsize=5, ecolor='black', alpha=0.85)
        for bar in bars:
            height = bar.get_height()
            if not np.isnan(height):
                ax.text(bar.get_x() + bar.get_width()/2, height + 0.03, f'{height:.2f}', ha='center', va='bottom', fontsize=9)
    
    ax.set_title(f'{metric} Scores', fontsize=15, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(systems, rotation=10, ha='right', fontsize=11)
    ax.set_xlabel('System', fontsize=13)
    ax.set_ylim(common_ylim)
    if i == 0:
        ax.set_ylabel('Mean Score', fontsize=13)
    ax.grid(True, axis='y', linestyle='--', alpha=0.7)
    ax.legend(title='Model', fontsize=10, title_fontsize=11)

fig.suptitle('Model Performance Metrics Comparison', fontsize=18, fontweight='bold', y=1.03)
plt.tight_layout(rect=[0, 0.02, 1, 0.98])
plt.show()
