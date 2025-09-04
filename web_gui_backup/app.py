__author__ = 'mkv-aql'
from flask import Flask, render_template, jsonify, Response
from ProgressDetection.web_gui.modules.classes.class_Task_List_Generator_V3 import ObserverTaskManager
import io
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use a non-GUI backend for server environmentss
import random
import time
import threading
import numpy as np

app = Flask(__name__)

# Data points for the animated plot
x_data = np.linspace(0, 10, 100)
y_data = np.sin(x_data)

# Function to update data for animation
def update_data():
    global y_data
    while True:
        y_data = np.sin(x_data) + np.random.uniform(-0.2, 0.2, size=len(x_data))  # Add noise
        time.sleep(2)  # Update every 2 seconds

# Start a background thread to update the plot data
threading.Thread(target=update_data, daemon=True).start()


# Route: Animated Plot (Image Streaming)
@app.route('/animated_plot')
def animated_plot():
    fig, ax = plt.subplots()
    ax.plot(x_data, y_data, color='blue')
    ax.set_title("Animated Sine Wave")
    ax.set_xlabel("X-axis")
    ax.set_ylabel("Y-axis")

    img = io.BytesIO()
    fig.savefig(img, format='png')
    img.seek(0)
    plt.close(fig) # This prevents memory leaks (full memory)

    return Response(img.getvalue(), mimetype='image/png')

# Route: JSON API Example
@app.route('/random_number')
def random_number():
    return jsonify({"number": random.randint(1, 100)})

# Simple Python function to be triggered
def calculate_something():
    return "Hello, Flask! The function ran successfully!"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/run_function', methods=['POST'])
def run_function():
    result = calculate_something()  # Run the function
    return jsonify({"message": result})  # Return JSON response


@app.route('/plot')
def plot():
    # Generate Matplotlib figure
    fig, ax = plt.subplots()
    ax.plot([0, 1, 2, 3], [10, 20, 25, 30], marker="o", linestyle="-", color="b")
    ax.set_title("Simple Matplotlib Plot")

    # Convert figure to a PNG image in memory
    img = io.BytesIO()
    fig.savefig(img, format='png')
    img.seek(0)

    # Return the image as a response
    return Response(img.getvalue(), mimetype='image/png')

@app.route('/generate_task_list')
def generate_task_list():
    try:
        manager = ObserverTaskManager(json_file_path="../task_lists/Task_list_1.json")
    except:
        manager = ObserverTaskManager(json_file_path="../data/Task_list_1.json")
    # manager.run() # This will generate prints only
    # Instead, we will return the data
    primitives = manager.generate_primitves()
    return jsonify({"primitives": primitives})
    # return "Task list generated successfully!"

if __name__ == '__main__':
    app.run(debug=True)
