import plotly.graph_objects as go
import json

# Data for the Wildlife Detection System phases
data = [
    {"Phase": "System Design & Setup", "Start_Week": 1, "End_Week": 2, "Tasks": ["Project structure setup", "Requirements analysis", "Technology selection", "Environment configuration"], "Status": "Completed"}, 
    {"Phase": "Core Detection Development", "Start_Week": 3, "End_Week": 5, "Tasks": ["YOLOv8 integration", "ROI selection implementation", "Species classification", "Real-time processing"], "Status": "Completed"}, 
    {"Phase": "Alert System & Dashboard", "Start_Week": 6, "End_Week": 8, "Tasks": ["Multi-channel alerts", "Flask dashboard", "Database integration", "Visualization components"], "Status": "Completed"}, 
    {"Phase": "Testing & Deployment", "Start_Week": 9, "End_Week": 10, "Tasks": ["Unit testing", "System integration testing", "Performance optimization", "Documentation"], "Status": "Completed"}
]

# Brand colors
colors = ['#1FB8CD', '#DB4545', '#2E8B57', '#5D878F']

# Abbreviated phase names (15 char limit)
phase_names = ['Design & Setup', 'Core Detection', 'Alert & Dash', 'Test & Deploy']

fig = go.Figure()

# Create Gantt chart bars
for i, phase_data in enumerate(data):
    start_week = phase_data['Start_Week']
    end_week = phase_data['End_Week']
    duration = end_week - start_week + 1
    
    # Create hover text with tasks
    tasks_text = '<br>'.join([task[:30] for task in phase_data['Tasks']])
    hover_text = f"<b>{phase_data['Phase']}</b><br>Weeks {start_week}-{end_week}<br>Status: {phase_data['Status']}<br><br>Key Tasks:<br>{tasks_text}"
    
    fig.add_trace(go.Bar(
        name=phase_names[i],
        x=[duration],
        y=[phase_names[i]],
        base=[start_week],
        orientation='h',
        marker=dict(color=colors[i]),
        hovertemplate=hover_text + '<extra></extra>',
        showlegend=True
    ))
    
    # Add milestone markers (key deliverables)
    milestones = {
        0: [1.5, 2.5],  # Mid and end points for Design & Setup
        1: [3.5, 4.5, 5.5],  # Key points for Core Detection
        2: [6.5, 7.5, 8.5],  # Key points for Alert & Dashboard
        3: [9.5, 10.5]  # Key points for Testing & Deployment
    }
    
    milestone_names = {
        0: ['Req Analysis', 'Setup Complete'],
        1: ['YOLO Integration', 'Classification', 'Real-time Proc'],
        2: ['Alert System', 'Dashboard', 'Integration'],
        3: ['Testing Done', 'Deployment']
    }
    
    for j, milestone_week in enumerate(milestones[i]):
        fig.add_trace(go.Scatter(
            x=[milestone_week],
            y=[phase_names[i]],
            mode='markers',
            marker=dict(
                symbol='diamond',
                size=10,
                color='white',
                line=dict(color=colors[i], width=2)
            ),
            name=milestone_names[i][j],
            hovertemplate=f"<b>{milestone_names[i][j]}</b><br>Week {milestone_week}<extra></extra>",
            showlegend=False
        ))

# Update layout
fig.update_layout(
    title='Wildlife Detection System Timeline',
    xaxis_title='Project Weeks',
    yaxis_title='Development Phase',
    barmode='overlay',
    legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5)
)

# Update axes
fig.update_xaxes(
    range=[0.5, 11],
    tickmode='linear',
    tick0=1,
    dtick=1,
    tickvals=list(range(1, 11)),
    ticktext=[f'{i}' for i in range(1, 11)],
    showgrid=True,
    gridcolor='lightgray',
    gridwidth=1
)

fig.update_yaxes(
    categoryorder='array',
    categoryarray=phase_names[::-1],  # Reverse to show in chronological order from top
    showgrid=True,
    gridcolor='lightgray',
    gridwidth=1
)

fig.update_traces(cliponaxis=False)

# Save the chart
fig.write_image('wildlife_timeline_gantt.png')