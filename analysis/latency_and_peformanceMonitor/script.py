import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Load CSV
df = pd.read_csv("data.csv")
df = df.dropna(axis=1, how='all')

# Clean up any hidden whitespace
df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)
df['Latency_text'] = pd.to_numeric(df['Latency_text'])

def parse_mean_std(value_str):
    if isinstance(value_str, str) and '±' in value_str:
        parts = value_str.replace('\u200b', '').replace('\u2009', '').split('±')
        return float(parts[0].strip()), float(parts[1].strip())
    try:
        return float(value_str), 0.0
    except:
        return np.nan, np.nan

metric_columns_config = {
    'llama3.1': ['empathy', 'surprise', 'engagement'],
    'gpt4o': ['empathy', 'surprise', 'engagement']
}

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
sorted_names = df.sort_values('Latency_text')['Name'].tolist()
plot_df['Name'] = pd.Categorical(plot_df['Name'], categories=sorted_names, ordered=True)

# Plotting
metrics = plot_df['Metric'].unique()
models = plot_df['Model'].unique()
systems = plot_df['Name'].cat.categories.tolist()
model_colors = {'llama3.1': '#0072B2', 'gpt4o': '#D55E00'}

x = np.arange(len(systems))
bar_width = 0.35

fig, axes = plt.subplots(1, len(metrics), figsize=(7 * len(metrics), 6), sharey=True, constrained_layout=True)
if len(metrics) == 1:
    axes = [axes]

for i, metric in enumerate(metrics):
    ax = axes[i]
    for j, model in enumerate(models):
        data = plot_df[(plot_df['Metric'] == metric) & (plot_df['Model'] == model)]
        data = data.set_index('Name').reindex(systems)
        means = data['Mean']
        stds = data['StdDev']
        pos = x + (j - 0.5) * bar_width
        bars = ax.bar(pos, means, bar_width, yerr=stds, capsize=5, label=model,
                      color=model_colors[model], alpha=0.85)
        for bar in bars:
            height = bar.get_height()
            if not np.isnan(height):
                ax.text(bar.get_x() + bar.get_width()/2, height + 0.02, f'{height:.2f}', ha='center', fontsize=9)

    ax.set_title(f'{metric} Scores', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(systems, rotation=10)
    ax.set_xlabel('System')
    if i == 0:
        ax.set_ylabel('Mean Score')
    ax.grid(True, axis='y', linestyle='--', alpha=0.7)
    ax.legend()

plt.suptitle('Model Performance Metrics Comparison', fontsize=16, fontweight='bold')
plt.show()

# --- Plot Latency ---
latency_data = df[['Name', 'Latency_text']].copy()
latency_data['Name'] = pd.Categorical(latency_data['Name'], categories=sorted_names, ordered=True)
latency_data.sort_values('Name', inplace=True)

plt.figure(figsize=(6, 5))
colors = ['#0072B2', '#D55E00']  # Same as used for model colors

bars = plt.bar(latency_data['Name'], latency_data['Latency_text'], color=colors)

plt.title('Inference Latency', fontsize=16, fontweight='bold')
plt.ylabel('Latency (s)', fontsize=13)
plt.xticks(rotation=10, ha='right', fontsize=11)
plt.yticks(fontsize=11)
plt.grid(True, axis='y', linestyle='--', alpha=0.7)

for bar in bars:
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, height + 1, f'{height:.2f}', ha='center', va='bottom', fontsize=10)

plt.tight_layout()
plt.show()
