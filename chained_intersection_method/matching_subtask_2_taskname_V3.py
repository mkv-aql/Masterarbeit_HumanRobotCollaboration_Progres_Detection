__author__ = 'mkv-aql'
import json
import networkx as nx
import matplotlib.pyplot as plt

task_lists_dir = '../task_lists'
with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)

# Extract the task list for the observer
observer_task_list = task_list["Task list for the observer"]

# example of 'Hammering Punch'
sub_task_to_find = ["Reach","Grasp","Move","Position","Apply Pressure",
			"Position","Apply Pressure","Position","Apply Pressure","Position","Apply Pressure",
			"Position","Apply Pressure","Position","Apply Pressure","Position","Apply Pressure","Move","Release"]

# Initialize all Task Names as potential matches
potential_task_names = set(observer_task_list.keys())

# Iterate through the sub-task list and filter Task Names based on sequence
for step, sub_task in enumerate(sub_task_to_find, 1):
    matching_task_names = set()

    for task_name in potential_task_names:
        sub_tasks = observer_task_list[task_name]
        if len(sub_tasks) >= step and sub_tasks[step - 1] == sub_task:
            matching_task_names.add(task_name)

    print(f"Step {step}: {len(matching_task_names)} Matching Sub Task '{sub_task}'")
    print(f" - Matching Task Names: {', '.join(matching_task_names)}")

    # Update the potential matches
    potential_task_names = matching_task_names

    # If only one Task Name is left, break the loop
    if len(potential_task_names) == 1:
        break

# Print the final result
if len(potential_task_names) == 1:
    print(f"\nFinal Task Name: {list(potential_task_names)[0]}")
else:
    print("\nCould not narrow down to a single Task Name.")

############################################################################################################

def draw_clean_tree(branching_factor, depth):
    """
    Creates and visualizes a clean tree structure with a specified branching factor and depth using matplotlib.

    Parameters:
        branching_factor (int): Number of children for each node.
        depth (int): Depth of the tree.
    """
    tree = nx.DiGraph()
    current_nodes = ["Root"]
    tree.add_node("Root")

    for level in range(1, depth + 1):
        next_nodes = []
        for parent_node in current_nodes:
            for child_index in range(branching_factor):
                child_node = f"Level {level} - Node {parent_node[-1]}{child_index}"
                tree.add_edge(parent_node, child_node)
                next_nodes.append(child_node)
        current_nodes = next_nodes

    # Generate positions for a clean tree layout
    pos = {}
    x_spacing = 1 / (branching_factor ** (depth - 1) + 1)
    y_spacing = 1 / (depth + 1)

    def assign_positions(node, x, y, level):
        pos[node] = (x, y)
        children = list(tree.successors(node))
        if children:
            start_x = x - (x_spacing * len(children) / 2)
            for i, child in enumerate(children):
                assign_positions(child, start_x + i * x_spacing, y - y_spacing, level + 1)

    assign_positions("Root", 0.5, 1, 0)

    # Draw the tree
    plt.figure(figsize=(12, 8))
    nx.draw(tree, pos, with_labels=True, node_size=3000, node_color="lightblue", font_size=8, font_weight="bold", arrows=False)
    plt.title(f"Clean Tree with Branching Factor {branching_factor} and Depth {depth}", fontsize=14)
    plt.show()

# Example with branching factor and depth
branching_factor = 3  # Number of children per node
depth = 4             # Depth of the tree

draw_clean_tree(branching_factor, depth)

