import cv2
import mediapipe as mp
import time

prev_time = 0

# Initialize MediaPipe Pose and drawing utilities
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

# Load video
video_path = "Media1.mp4"  # Replace with your actual video path
cap = cv2.VideoCapture(video_path)

# Optional: Output video writer
output_path = f"annotated_output_{video_path.split('.')[0]}.mp4"
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
fps = cap.get(cv2.CAP_PROP_FPS)
frame_size = (int(cap.get(3)), int(cap.get(4)))
out = cv2.VideoWriter(output_path, fourcc, fps, frame_size)

# Initialize pose estimation
with mp_pose.Pose(static_image_mode=False,
                  model_complexity=2, # Heavy model, high accuracy, slowest
                  enable_segmentation=False,
                  min_detection_confidence=0.1,
                  min_tracking_confidence=0.1) as pose:

    while cap.isOpened():
        # FPS calculation
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if prev_time else 0
        prev_time = curr_time


        ret, frame = cap.read()
        if not ret:
            break

        # Convert image to RGB
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process image
        results = pose.process(image_rgb)

        # Draw landmarks on original frame
        if results.pose_landmarks:
            mp_drawing.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=3, circle_radius=3),
                mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=3)
            )

            # Draw FPS on top-right corner
            cv2.putText(frame, f'FPS: {int(fps)}',
                        org=(frame_size[0] - 320, 80),
                        fontFace=cv2.FONT_HERSHEY_SIMPLEX,
                        fontScale=2,
                        color=(255, 255, 255),
                        thickness=6)

        # Show result
        cv2.imshow('Pose Detection', frame)
        out.write(frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

# Clean up
cap.release()
out.release()
cv2.destroyAllWindows()
