__author__ = 'mkv-aql'
from flask import Flask, render_template, jsonify, Response, request
from ProgressDetection.web_gui.modules.classes.class_Task_List_Generator_V3 import ObserverTaskManager
from ProgressDetection.web_gui.modules import settings
from ProgressDetection.web_gui.modules.example_functions.functions import process_input, StringReverser
from ProgressDetection.web_gui.modules.objectives_checklist import initialize_checklists
from ProgressDetection.web_gui.modules.objectives_checklist import class_initialize_checklists
import io
import matplotlib.pyplot as plt
import matplotlib
import random
import time
import threading
import numpy as np
import json
matplotlib.use('Agg')  # Use a non-GUI backend for server environments

app = Flask(__name__)

# Private variable for CHOSEN_JSON_ID in app.py
CHOSEN_JSON_ID_LOCAL = settings.CHOSEN_JSON_ID

# SELECT JSON FILE FROM DROP DOWN MENU ------------------------------------------------------------------------- START
# LOAD JSON FILE
# --------------
DATA_FOLDER = "data"
AVAILABLE_FILES = [
    "Task_list_1.json",
    "Task_list_2.json",
    "Task_list_3.json",
    "Task_list_4.json",
    "Task_list_5.json"
]

TASK_OBJECTIVES = []

for i in range(len(AVAILABLE_FILES)):
    with open(f'{DATA_FOLDER}/{AVAILABLE_FILES[i]}', 'r') as f:
        objective_list = json.load(f)
        TASK_OBJECTIVES.append(objective_list["Task List for the worker"])
# print shape of TASK_OBJECTIVES
# print(len(TASK_OBJECTIVES))
# print(len(TASK_OBJECTIVES[0]))
# print(TASK_OBJECTIVES)

def load_json_file(filename):
    with open(f'{DATA_FOLDER}/{filename}', 'r') as f:
        task_list = json.load(f)
    return task_list


@app.route('/json_file_list', methods=['POST'])
def get_objective_list():
    """Return list from the selected JSON file."""
    data = request.json
    filename = data.get("filename")

    print(f"Received filename: {filename}")  # Debugging

    # Get index number of filename in AVAILABLE_FILES
    global CHOSEN_JSON_ID_LOCAL
    CHOSEN_JSON_ID_LOCAL = AVAILABLE_FILES.index(filename)
    checklist = initialize_checklists.load_checklist(CHOSEN_JSON_ID_LOCAL)

    if filename not in AVAILABLE_FILES:
        return jsonify({"error": "Invalid file selection"}), 400

    json_data = load_json_file(filename)

    print(f"Returning JSON Data: {json_data}")  # Debugging

    return jsonify(json_data)
    # return render_template('checklist_snippet.html', files=AVAILABLE_FILES, checklist=checklist) # redundant, refreshed in 'refresh_checklist()' but can be used for debugging


@app.route('/refresh_checklist_div')
def refresh_checklist():
    global CHOSEN_JSON_ID_LOCAL
    checklist = initialize_checklists.load_checklist(CHOSEN_JSON_ID_LOCAL)
    return render_template('checklist_snippet.html', files=AVAILABLE_FILES, checklist=checklist)

# SELECT JSON FILE FROM DROP DOWN MENU ---------------------------------------------------------------------------- END

# EXAMPLE ANIMATED MATPLOTLIB PLOT ------------------------------------------------------------------------------ START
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
    ax.set_title("Hell world Animated Sine Wave")
    ax.set_xlabel("X-axis")
    ax.set_ylabel("Y-axis")

    img = io.BytesIO()
    fig.savefig(img, format='png')
    img.seek(0)
    plt.close(fig) # This prevents memory leaks (full memory)

    return Response(img.getvalue(), mimetype='image/png')
# EXAMPLE ANIMATED MATPLOTLIB PLOT -------------------------------------------------------------------------------- END

# Route: JSON API Example
@app.route('/random_number')
def random_number():
    return jsonify({"number": random.randint(1, 100)})

@app.route('/')
def index():
    """Render checklist"""
    global CHOSEN_JSON_ID_LOCAL
    # checklist = initialize_checklists.load_checklist(settings.CHOSEN_JSON_ID) # Using settings.py
    checklist = initialize_checklists.load_checklist(CHOSEN_JSON_ID_LOCAL)

    return render_template('index.html', files = AVAILABLE_FILES, checklist=checklist)

# OBJECTIVE CHECKLIST UPDATE ------------------------------------------------------------------------------------- START
@app.route('/update_objective_checklist', methods=['POST'])
def update_task():
    """Update task status (checked/unchecked)."""
    data = request.json
    task_id = data.get("id")
    done = data.get("done")

    global CHOSEN_JSON_ID_LOCAL
    # checklist = initialize_checklists.load_checklist(settings.CHOSEN_JSON_ID) # Using settings.py
    checklist = initialize_checklists.load_checklist(CHOSEN_JSON_ID_LOCAL)

    for task in checklist:
        if task["id"] == task_id:
            task["done"] = done
            break

    # save_checklist(checklist)
    return jsonify({"message": "Checklist updated successfully"})
# OBJECTIVE CHECKLIST UPDATE -------------------------------------------------------------------------------------- END

# EXAMPLE TRIGGER BUTTON WITH OUTPUT FUNCTION ------------------------------------------------------------------- START
# Simple Python function to be triggered
def external_function_example():
    return "Hello, Flask! The function ran successfully!"


@app.route('/trigger_function', methods=['POST'])
def run_function():
    result = external_function_example()  # Run the function
    return jsonify({"message": result})  # Return JSON response
# EXAMPLE TRIGGER BUTTON WITH OUTPUT FUNCTION --------------------------------------------------------------------- END

@app.route('/static_plot')
def plot():
    # Generate Matplotlib figure
    fig, ax = plt.subplots()
    ax.plot([0, 1, 2, 3], [10, 20, 25, 40], marker="o", linestyle="-", color="b")
    ax.set_title("Simple Matplotlib Plot")

    # Convert figure to a PNG image in memory
    img = io.BytesIO()
    fig.savefig(img, format='png')
    img.seek(0)

    # Return the image as a response
    return Response(img.getvalue(), mimetype='image/png')

# OLD VERSION DATA STREAMER FUNCTION ---------------------------------------------------------------------------- START
@app.route('/generate_task_list', methods=['POST'])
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
# OLD VERSION DATA STREAMER FUNCTION ------------------------------------------------------------------------------ END

@app.route('/get_task_objectives', methods=['POST'])
def get_task_objectives():
    """

    """
    return 0

@app.route('/task_objective_checklist', methods=['POST'])
def task_objective_checklist():
    """
    Updates the task objective checklist
    """
    return 0

@app.route('/simulator_parameters', methods=['POST'])
def get_simulator_parameters():
    """
    Set simulator (set settings.py --> that will change data streamer) parameters

    """
    data = request.json # Get data from frontend
    param1 = data.get("param1", "default1") # Number of false positive actions
    param2 = data.get("param2", "default2") # Probability noise %
    param3 = data.get("param3", "default3") # Overlap %
    param4 = data.get("param4", "default4") # Minimum delay time
    param5 = data.get("param5", "default5") # Maximum delay time
    param6 = data.get("param6", "default6") # Simulator runtime
    param7 = data.get("param7", "default7") # Print steps into console
    param8 = data.get("param8", "default8") #Print steps Delay

    # Set the parameters in settings.py
    set_simulator_parameters(param1, param2, param3, param4, param5, param6, param7, param8)
    return 0

def set_simulator_parameters(param1=4, param2=10, param3=10, param4=0,
                             param5=0, param6=0, param7=False, param8=0.5):
    """
    Set simulator (set settings.py --> that will change data streamer) parameters

    """
    settings.NO_OF_FALSE_ACTIONS = param1  # Number of false actions to insert into distribution probability list
    settings.NOISE_PROBABILITY = param2  # 0 to 100, 0 lowest possibility of false actions. Default is 10. Higher noise probability means higher chance of false actions being higher than true actions
    settings.OVERLAP = param3  # 0 to 40, 0 is no overlap. Default is 10. Higher overlap means higher chance of false actions being higher than true actions
    settings.SIMULATED_DELAY_MIN = param4  # Minimum delay to simulate data stream. 0 is default. can be overridden by the run_threaded_function function
    settings.SIMULATED_DELAY_MAX = param5  # Maximum delay to simulate data stream. 0 is default. can be overridden by the run_threaded_function function
    settings.RUN_TIME = param6  # 0 is infinite loop, else run for the specified time
    settings.PRINT_STEPS = param7  # True to print each step of the process
    settings.PRINT_STEPS_DELAY = param8  # Delay between each step print

    return 0

@app.route('/run_data_stream', methods=['POST'])
def run_data_stream():
    """
    Run the data streamer
    """


    return 0


## EXAMPLE FUNCTION
# @app.route('/example_function_get_entries', methods=['GET','POST']) # After function run, it will go to the /example_function_get_entries route. Will break other functions
@app.route('/', methods=['GET','POST'])
def example_function_get_entries():
    """
    Example function to get entries from the frontend
    """
    result = None
    reversed_name = None

    if request.method == "POST":
        # Retrieve form data
        user_string = request.form.get("string")
        user_age = request.form.get("age")
        user_subscribe = request.form.get("subscribe")  # 'yes' if checked, None otherwise

        # Convert age to integer safely (could handle errors in production)
        user_age = int(user_age) if user_age else 0

        # Use our function from functions.py
        result = process_input(user_string, user_age, user_subscribe)

        # Use the StringReverser class to reverse the name
        reverser = StringReverser()
        reversed_name = reverser.reverse(user_string)

    # Re-load the checklist each time if needed
    global CHOSEN_JSON_ID_LOCAL
    # checklist = initialize_checklists.load_checklist(settings.CHOSEN_JSON_ID) # Using settings.py
    checklist = initialize_checklists.load_checklist(CHOSEN_JSON_ID_LOCAL)

    return render_template(
        "index.html",
        result_example=result,
        reversed_name=reversed_name,
        files=AVAILABLE_FILES,
        checklist=checklist
    )


if __name__ == '__main__':
    app.run(debug=True)
