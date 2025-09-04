__author__ = 'mkv-aql'
import networkx as nx
import matplotlib.pyplot as plt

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
branching_factor = 2  # Number of children per node
depth = 4             # Depth of the tree

draw_clean_tree(branching_factor, depth)
