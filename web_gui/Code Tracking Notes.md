# placeholder
## html front
```

```

## html back
```

```

## python back
```

```

# Old version data streamer:
## html front
```
<br><br>
<button onclick="generateTaskList()">Generate Task List (Simulator V1 OLD)</button>
<div class="scrollable-output" style="margin-top: 20px; font-size: 18px;">
<p id="random_primitives_input"  class="mt-3 text-success"></p><br>
</div>
```


## html back
```
async function generateTaskList() {
    const response = await fetch('/generate_task_list', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
    });
    
    const result = await response.json();
    if (result.error) {
        alert(result.error);
        return;
    }
    
    document.getElementById("random_primitives_input").innerHTML = "";
    let index = 0;
    
    function displayNextElement() {
        if (index < result.primitives.length) {
            const newElement = document.createElement("p");
            newElement.innerText = result.primitives[index];
            document.getElementById("random_primitives_input").appendChild(newElement);
            index++;
            setTimeout(displayNextElement, 3000);
        }
    }
    
    displayNextElement();
    }
```
* Automatic scroll to bottom of scrollable div after new element of action list is added
```
function scrollToBottom() {
                  const div = document.getElementById("random_primitives_input");
                  div.scrollTop = div.scrollHeight;
        }
```

## style.css
* Add the following to style.css to get a scrollable output
```
.scrollable-output {
    height: 200px;               /* Fixed height */
    overflow-y: auto;            /* Vertical scroll */
    border: 1px solid #ccc;      /* Optional border */
    padding: 10px;
    background-color: #f9f9f9;   /* Optional background */
  }
```

## python back
```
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
```

# Example animated matplotlib plot 
## html front
```
<h2>Flask Matplotlib Plot Example</h2>
<button onclick="refreshPlot()">Generate Plot</button>
<br><br>
<img id="plot_2" src="/animated_plot" alt="Animated Plot" width="600">
```

## html back
```
function refreshPlot_2_animated() {
    document.getElementById("plot_2_animated").src = "/animated_plot?" + new Date().getTime();
}

window.onload = function () {
    setInterval(refreshPlot_2_animated, 3000);
};
```

## python back
```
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
```

# Example of a static plot with button
## html front
```
<h2>Flask Matplotlib Plot Example</h2>
<button onclick="refreshPlot()">Generate Plot</button>
<img id="plot_1" src="/static_plot" alt="Static Plot" width="600">
```

## html back
```
function refreshPlot() {
            document.getElementById("plot_1_static").src = "/static_plot?" + new Date().getTime();
        }
```

## python back
```
@app.route('/static_plot')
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
```

# Example trigger button with output function
## html front
```
<button onclick="triggerFunction()" class="btn btn-primary mt-3">Trigger Function</button>
<p id="triggerFunction_result" class="mt-3 text-success" style="color:grey"></p>
```

## html back
```
async function triggerFunction() {
    const response = await fetch('/trigger_function', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
    });
    const result = await response.json();
    document.getElementById("triggerFunction_result").innerText = result.message;
}
```

## python back
```
def external_function_example():
    return "Hello, Flask! The function ran successfully!"

@app.route('/trigger_function', methods=['POST'])
def run_function():
    result = external_function_example()  # Run the function
    return jsonify({"message": result})  # Return JSON response
```


# Selecting json file from drop down menu
* html front moved to separate html file called checklist_snippet.html in order to be refreshable in a specific div
* The checklist is now refreshed in a specific div
* Working with 'Display objectives checklist'

## html front (checklist_snippet.html)
```
<h1>Task Checklist</h1>
            {% for task in checklist %}
                <div class="task">
                    <label>
                        <input
                          type="checkbox"
                          {% if task.done %}checked{% endif %}
                          onchange="updateObjectiveTask({{ task.id }}, this)"
                        >
                        {{ task.task }}
                    </label>
                </div>
            {% endfor %}
```

## html front (index.html)
```
<div id="checklist-container" class="checklist-container">
            {% include 'checklist_snippet.html' %}
        </div>
```

## html back
```
async function fetchJSONList() {
            const selectedFile = document.getElementById("jsonSelect").value;

            const response = await fetch('/json_file_list', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ filename: selectedFile })
            });


        }

        async function refreshChecklistDIV() {
            const response = await fetch('/refresh_checklist_div');
            const html = await response.text();
            document.getElementById("checklist-container").innerHTML = html;
        }
```

## python back
```
# Private variable for CHOSEN_JSON_ID in app.py
CHOSEN_JSON_ID_LOCAL = settings.CHOSEN_JSON_ID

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
```


# Display objectives checklist
* html front moved to separate html file called checklist_snippet.html in order to be refreshable in a specific div
* The checklist is now refreshed in a specific div
* Working with 'Selecting json file from drop down menu'

## html front (checklist_snippet.html)
```
<h1>Task Checklist</h1>
            {% for task in checklist %}
                <div class="task">
                    <label>
                        <input
                          type="checkbox"
                          {% if task.done %}checked{% endif %}
                          onchange="updateObjectiveTask({{ task.id }}, this)"
                        >
                        {{ task.task }}
                    </label>
                </div>
            {% endfor %}
```

## html front (index.html)
```
<div id="checklist-container" class="checklist-container">
            {% include 'checklist_snippet.html' %}
        </div>
```

## html back
```
async function updateObjectiveTask(taskId, checkbox) {
                    const isChecked = checkbox.checked;

                    const response = await fetch('/update_objective_checklist', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ id: taskId, done: isChecked })
                    });

                    const result = await response.json();
                    console.log(result.message);
        }
```

## python back
```
@app.route('/update_objective_checklist', methods=['POST'])
def update_task():
    """Update task status (checked/unchecked)."""
    data = request.json
    task_id = data.get("id")
    done = data.get("done")

    checklist = initialize_checklists.load_checklist(settings.CHOSEN_JSON_ID)

    for task in checklist:
        if task["id"] == task_id:
            task["done"] = done
            break

    # save_checklist(checklist)
    return jsonify({"message": "Checklist updated successfully"})
    
@app.route('/')
def index():
    """Render checklist"""
    checklist = initialize_checklists.load_checklist(settings.CHOSEN_JSON_ID)

    return render_template('index.html', checklist=checklist)
```