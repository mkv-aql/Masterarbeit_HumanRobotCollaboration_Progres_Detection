import cv2
import numpy as np
import itertools
from PIL import ImageFont, ImageDraw, Image

# ----- Configuration -----
width, height = 1280, 400
line_height = 40
frame_rate = 1             # Frames per second
frame_duration = 10         # Number of visible lines
total_seconds = 10         # Length of video in seconds
total_frames = frame_rate * total_seconds
output_file = f"console_scroll_video_FPS_{frame_rate}.mp4"

# ----- Font Setup -----
# Update this to a monospaced font path on your OS
font_path = "C:/Windows/Fonts/consola.ttf"  # Windows
# font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"  # Linux

font = ImageFont.truetype(font_path, 22)

# ----- Data Stream -----
data_stream = [
    [['Apply Pressure', 0.05], ['Grasp', 0.12], ['Release', 0.07], ['Move', 0.45], ['Position', 0.03], ['None', 0.12], ['Reach', 0.16]],
    [['Apply Pressure', 0.04], ['Grasp', 0.10], ['Release', 0.09], ['Move', 0.44], ['Position', 0.04], ['None', 0.12], ['Reach', 0.17]],
    [['Apply Pressure', 0.03], ['Grasp', 0.11], ['Release', 0.06], ['Move', 0.47], ['Position', 0.03], ['None', 0.11], ['Reach', 0.19]],
    [['Apply Pressure', 0.06], ['Grasp', 0.08], ['Release', 0.07], ['Move', 0.46], ['Position', 0.05], ['None', 0.10], ['Reach', 0.18]],
    [['Apply Pressure', 0.05], ['Grasp', 0.09], ['Release', 0.08], ['Move', 0.43], ['Position', 0.04], ['None', 0.12], ['Reach', 0.19]],
    [['Apply Pressure', 0.04], ['Grasp', 0.10], ['Release', 0.06], ['Move', 0.48], ['Position', 0.02], ['None', 0.11], ['Reach', 0.19]],
]

# ----- Video Writer -----
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
video_writer = cv2.VideoWriter(output_file, fourcc, frame_rate, (width, height))

# ----- Frame Generation -----
console_lines = []
data_cycle = itertools.cycle(data_stream)

for _ in range(total_frames):
    entry = next(data_cycle)
    line = ', '.join([f"{label} {prob:.2f}" for label, prob in entry])

    console_lines.append(entry)
    if len(console_lines) > frame_duration:
        console_lines.pop(0)

    # Create black background
    img = Image.new('RGB', (width, height), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Draw lines
    for i, entry in enumerate(console_lines):
        y = i * line_height + 50
        x = 50

        for label, prob in entry:
            # Draw label in green
            draw.text((x, y), label, font=font, fill=(0, 255, 0))
            label_width = draw.textlength(label, font=font)

            # Draw probability in yellow (or any color you like)
            prob_text = f" {prob:.2f}, "
            draw.text((x + label_width, y), prob_text, font=font, fill=(255, 255, 0))

            # Update x for next item
            prob_width = draw.textlength(prob_text, font=font)
            x += label_width + prob_width

    # Convert and write frame
    frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    video_writer.write(frame)

video_writer.release()
print(f"✅ Video saved as: {output_file}")
