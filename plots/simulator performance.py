import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io

# Prepare the raw data again after code reset
data = """
no_of_false_actions,no_of_none_actions,overlap,noise_probability,frames_per_second,time_per_actions,randomize_time_per_actions_range,Comment
0,0,0,0,1,1,0,successful
0,0,0,0,2,1,0,successful
0,0,0,0,10,1,0,successful
0,0,0,0,20,1,0,successful
0,0,0,0,30,1,0,successful
0,0,0,0,1,2,0,predicts_2_tasks
0,0,0,0,1,10,0,predicts_2_tasks
0,0,0,0,1,20,0,predicts_2_tasks
0,0,0,0,1,30,0,predicts_2_tasks
0,0,0,0,10,2,0,successful
0,0,0,0,20,2,0,successful
0,0,0,0,30,2,0,failure
0,0,0,0,10,10,0,successful
0,0,0,0,20,10,0,successful
0,0,0,0,30,10,0,failure
0,0,0,0,10,20,0,successful
0,0,0,0,20,20,0,successful
0,0,0,0,30,20,0,failure
0,0,0,0,10,30,0,successful
0,0,0,0,20,30,0,successful
0,0,0,0,30,30,0,failure
1,0,0,0,20,10,0,successful
5,0,0,0,20,10,0,successful
10,0,0,0,20,10,0,predicts_2_tasks
5,1,0,0,20,10,0,successful
5,5,0,0,20,10,0,failure
1,5,0,0,20,10,0,failure
4,4,0,0,20,10,0,successful
4,4,0,0,20,10,1,successful
4,4,0,0,20,10,2,successful
4,4,0,0,20,10,3,successful
4,4,0,0,20,10,4,successful
4,4,0,0,20,10,5,successful
"""

# Load the data into a DataFrame
df = pd.read_csv(io.StringIO(data))

# Convert comment labels to numeric for plotting
df['OutcomeNumeric'] = df['Comment'].map({
    'successful': 1,
    'predicts_2_tasks': 0.5,
    'failure': 0
})

# Create a pivot table
pivot_numeric = df.pivot_table(index='time_per_actions', columns='frames_per_second',
                               values='OutcomeNumeric', aggfunc='mean')

# Redraw with line widths based on order (thicker = earlier in plotting, thinner = later)
plt.figure(figsize=(10, 6))

# Reverse the order of plotting so thickest lines go to the back
unique_tpa_sorted = sorted(df['time_per_actions'].unique(), reverse=True)
markers = ['o', 's', 'D', '^', 'v', '*', 'P', 'X']
colors = sns.color_palette("husl", len(unique_tpa_sorted))

for i, tpa in enumerate(unique_tpa_sorted):
    subset = df[df['time_per_actions'] == tpa]
    plt.plot(subset['frames_per_second'], subset['OutcomeNumeric'],
             marker=markers[i % len(markers)],
             label=f'Time/Action = {tpa}s',
             linestyle='-',
             linewidth=6 - (i * 2),  # decreasing thickness
             alpha=0.9,
             color=colors[i])

plt.title("Prediction Outcome vs FPS at Varying Time per Action (Styled by Thickness)")
plt.xlabel("Frames Per Second (FPS)")
plt.ylabel("Outcome Score (1 = Success, 0.5 = Early, 0 = Failure)")
plt.legend(title="Time per Action", bbox_to_anchor=(1.05, 1), loc='upper left')
plt.grid(True)
plt.tight_layout()
plt.show()

