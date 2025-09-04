__author__ = 'mkv-aql'
import tkinter as tk

# Create a simple window with 2 columns and 4 rows
window = tk.Tk()
window.title("Simple Window")
window.geometry("800x800")

# Create a label widget
label = tk.Label(window, text="Hello World!")
label.grid(row=0, column=0)

# Create a button widget
button = tk.Button(window, text="Click Me!")
button.grid(row=0, column=1)

# Create an entry widget
entry = tk.Entry(window)
entry.grid(row=1, column=0)

# Create a text widget
text = tk.Text(window)

# Insert text into the text widget
text.insert(tk.END, "Hello World!!!")
text.grid(row=1, column=1)

# Run the main loop
window.mainloop()

