import cv2
import numpy as np
import random
import itertools
from PIL import ImageFont, ImageDraw, Image

# --- Configuration ---
width, height = 720, 480
line_height = 30
frame_rate = 15
total_seconds = 10
total_frames = total_seconds * frame_rate
output_file = f"matrix_data_stream_FPS_{frame_rate}.mp4"

# --- Font Setup ---
font_path = "C:/Windows/Fonts/consola.ttf"  # Use a monospaced font
font = ImageFont.truetype(font_path, 20)

# --- Data Stream: Full Distributions ---
data_stream = [
    [['Apply Pressure', 0.05], ['Grasp', 0.12], ['Release', 0.07], ['Move', 0.45], ['Position', 0.03], ['None', 0.12], ['Reach', 0.16]],
    [['Apply Pressure', 0.04], ['Grasp', 0.1],  ['Release', 0.09], ['Move', 0.44], ['Position', 0.04], ['None', 0.12], ['Reach', 0.17]],
    [['Apply Pressure', 0.03], ['Grasp', 0.11], ['Release', 0.06], ['Move', 0.47], ['Position', 0.03], ['None', 0.11], ['Reach', 0.19]],
    [['Apply Pressure', 0.06], ['Grasp', 0.08], ['Release', 0.07], ['Move', 0.46], ['Position', 0.05], ['None', 0.1],  ['Reach', 0.18]],
    [['Apply Pressure', 0.05], ['Grasp', 0.09], ['Release', 0.08], ['Move', 0.43], ['Position', 0.04], ['None', 0.12], ['Reach', 0.19]],
    [['Apply Pressure', 0.04], ['Grasp', 0.1],  ['Release', 0.06], ['Move', 0.48], ['Position', 0.02], ['None', 0.11], ['Reach', 0.19]],
]


# --- Video Writer ---
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
video_writer = cv2.VideoWriter(output_file, fourcc, frame_rate, (width, height))

# --- Stream Loop ---
data_cycle = itertools.cycle(data_stream)

for _ in range(total_frames):
    frame_data = list(next(data_cycle))
    # random.shuffle(frame_data)  # Optional: Shuffle for matrix effect

    img = Image.new('RGB', (width, height), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    for i, (label, prob) in enumerate(frame_data):
        y = i * line_height + 50
        x = 50

        # Draw label in green
        draw.text((x, y), label, font=font, fill=(0, 255, 0))
        label_width = draw.textlength(label, font=font)

        # Draw probability in yellow
        prob_text = f" {prob:.2f}"
        draw.text((x + label_width, y), prob_text, font=font, fill=(255, 255, 0))

    frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    video_writer.write(frame)

video_writer.release()
print(f"✅ Video saved as: {output_file}")
