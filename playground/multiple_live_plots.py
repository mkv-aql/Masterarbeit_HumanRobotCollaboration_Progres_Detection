import matplotlib.pyplot as plt
import matplotlib.animation as animation
import random
from collections import deque

def create_live_plot(ax, color, title):
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1)
    ax.set_title(title)
    ax.set_xlabel("Time")
    ax.set_ylabel("Value")
    line, = ax.plot([], [], color=color)
    history = deque([0]*100, maxlen=100)

    def update(frame):
        history.append(random.random())
        line.set_data(range(len(history)), list(history))
        return [line]

    return update

# Create multiple figures
figs = []
animations = []

configs = [
    ("Sensor A", "red"),
    ("Sensor B", "blue"),
    ("Sensor C", "green"),
    ("Sensor D", "purple")
]

for title, color in configs:
    fig, ax = plt.subplots()
    fig.canvas.manager.set_window_title(title)
    update_fn = create_live_plot(ax, color, title)
    ani = animation.FuncAnimation(fig, update_fn, interval=33, blit=True)
    figs.append(fig)
    animations.append(ani)

plt.show()  # This shows all the windows
