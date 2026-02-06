import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Create the data from the provided JSON
data = [
    {"Feature Category": "Detection & Recognition", "Feature": "YOLOv8 Object Detection", "Implementation_Status": "Complete", "Complexity": "High"},
    {"Feature Category": "Detection & Recognition", "Feature": "Species Classification", "Implementation_Status": "Complete", "Complexity": "Medium"},
    {"Feature Category": "Detection & Recognition", "Feature": "ROI-based Monitoring", "Implementation_Status": "Complete", "Complexity": "Medium"},
    {"Feature Category": "Detection & Recognition", "Feature": "Real-time Processing", "Implementation_Status": "Complete", "Complexity": "High"},
    {"Feature Category": "Alert System", "Feature": "Telegram Bot Alerts", "Implementation_Status": "Complete", "Complexity": "Medium"},
    {"Feature Category": "Alert System", "Feature": "Email Notifications", "Implementation_Status": "Complete", "Complexity": "Low"},
    {"Feature Category": "Alert System", "Feature": "SMS via Twilio", "Implementation_Status": "Complete", "Complexity": "Medium"},
    {"Feature Category": "Alert System", "Feature": "Desktop Notifications", "Implementation_Status": "Complete", "Complexity": "Low"},
    {"Feature Category": "Alert System", "Feature": "Risk-based Alert Levels", "Implementation_Status": "Complete", "Complexity": "Low"},
    {"Feature Category": "Data Management", "Feature": "SQLite Database Storage", "Implementation_Status": "Complete", "Complexity": "Medium"},
    {"Feature Category": "Data Management", "Feature": "Detection History Tracking", "Implementation_Status": "Complete", "Complexity": "Low"},
    {"Feature Category": "Data Management", "Feature": "Automated Data Cleanup", "Implementation_Status": "Complete", "Complexity": "Low"},
    {"Feature Category": "User Interface", "Feature": "Web Dashboard", "Implementation_Status": "Complete", "Complexity": "High"},
    {"Feature Category": "User Interface", "Feature": "Real-time Charts", "Implementation_Status": "Complete", "Complexity": "Medium"},
    {"Feature Category": "User Interface", "Feature": "Detection Visualization", "Implementation_Status": "Complete", "Complexity": "Medium"},
    {"Feature Category": "System Integration", "Feature": "Multi-threaded Processing", "Implementation_Status": "Complete", "Complexity": "Medium"},
    {"Feature Category": "System Integration", "Feature": "Configuration Management", "Implementation_Status": "Complete", "Complexity": "Low"},
    {"Feature Category": "System Integration", "Feature": "Logging & Monitoring", "Implementation_Status": "Complete", "Complexity": "Low"}
]

df = pd.DataFrame(data)

# Create abbreviated feature names to fit 15 character limit
df['Feature_Short'] = df['Feature'].apply(lambda x: 
    x.replace('YOLOv8 Object Detection', 'YOLOv8 Detect')
     .replace('Species Classification', 'Species Class')
     .replace('ROI-based Monitoring', 'ROI Monitor')
     .replace('Real-time Processing', 'Real-time Proc')
     .replace('Telegram Bot Alerts', 'Telegram Alert')
     .replace('Email Notifications', 'Email Notify')
     .replace('Desktop Notifications', 'Desktop Notify')
     .replace('Risk-based Alert Levels', 'Risk Alerts')
     .replace('SQLite Database Storage', 'SQLite DB')
     .replace('Detection History Tracking', 'History Track')
     .replace('Automated Data Cleanup', 'Auto Cleanup')
     .replace('Real-time Charts', 'RT Charts')
     .replace('Detection Visualization', 'Detect Visual')
     .replace('Multi-threaded Processing', 'Multi-thread')
     .replace('Configuration Management', 'Config Mgmt')
     .replace('Logging & Monitoring', 'Log Monitor')
)

# Create abbreviated category names to fit 15 character limit
df['Category_Short'] = df['Feature Category'].apply(lambda x:
    x.replace('Detection & Recognition', 'Detection')
     .replace('System Integration', 'System Int')
     .replace('Data Management', 'Data Mgmt')
     .replace('User Interface', 'UI')
)

# Calculate feature counts per category
category_counts = df.groupby('Feature Category').size().reset_index(name='count')

# Color mapping for complexity
color_map = {
    'High': '#DB4545',    # Red
    'Medium': '#D2BA4C',  # Orange/Yellow
    'Low': '#2E8B57'      # Green
}

# Create hierarchical structure for sunburst
ids = []
labels = []
parents = []
values = []
colors = []

# Add root
ids.append('Wildlife System')
labels.append('Wildlife System')
parents.append('')
values.append(len(df))
colors.append('#1FB8CD')

# Add categories
for _, row in category_counts.iterrows():
    cat_id = row['Feature Category']
    cat_short = df[df['Feature Category']==cat_id]['Category_Short'].iloc[0]
    ids.append(cat_id)
    labels.append(f"{cat_short} ({row['count']})")
    parents.append('Wildlife System')
    values.append(row['count'])
    colors.append('#5D878F')

# Add individual features
for _, row in df.iterrows():
    feature_id = f"{row['Feature Category']}_{row['Feature']}"
    ids.append(feature_id)
    labels.append(row['Feature_Short'])
    parents.append(row['Feature Category'])
    values.append(1)
    colors.append(color_map[row['Complexity']])

# Create sunburst chart
fig = go.Figure(go.Sunburst(
    ids=ids,
    labels=labels,
    parents=parents,
    values=values,
    marker=dict(colors=colors),
    branchvalues="total",
    maxdepth=3,
    hovertemplate='<b>%{label}</b><br>Features: %{value}<extra></extra>'
))

fig.update_layout(
    title="Wildlife Detection System Features",
    font_size=12
)

# Save the chart
fig.write_image("wildlife_system_architecture.png")