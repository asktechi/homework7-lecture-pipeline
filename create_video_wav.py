#!/usr/bin/env python3
import cv2
import numpy as np
from pathlib import Path

print("="*50)
print("CREATING VIDEO FROM YOUR TEST FILES")
print("="*50)

# Find your project
projects_dir = Path("projects")
projects = sorted(projects_dir.glob("project_*"))

if not projects:
    print("No project found!")
    exit(1)

latest_project = projects[-1]
print(f"\nUsing project: {latest_project.name}")

images_dir = latest_project / "slide_images"
audio_dir = latest_project / "audio"

# Get all images and audio
images = sorted(images_dir.glob("slide_*.png"))
audios = sorted(audio_dir.glob("slide_*.wav"))

print(f"Found {len(images)} images")
print(f"Found {len(audios)} audio files")

if len(images) == 0 or len(audios) == 0:
    print("Missing files!")
    exit(1)

# Get first image dimensions
first_img = cv2.imread(str(images[0]))
height, width = first_img.shape[:2]
print(f"Image size: {width}x{height}")

# Estimate duration for each audio (3 seconds each for our test)
# In real pipeline, you'd get actual duration
duration_per_slide = 3.0

# Create video
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('test_output.mp4', fourcc, 30, (width, height))

print("\nCreating video...")
for i, img_path in enumerate(images, 1):
    print(f"  Processing slide {i}...")
    
    # Read image
    img = cv2.imread(str(img_path))
    
    # Calculate frames (3 seconds at 30 fps = 90 frames)
    total_frames = int(duration_per_slide * 30)
    
    # Write the same image for all frames
    for frame_num in range(total_frames):
        out.write(img)

out.release()

print(f"\n✅ Video created: test_output.mp4")

# Check file size
video_path = Path('test_output.mp4')
if video_path.exists():
    size_kb = video_path.stat().st_size / 1024
    print(f"File size: {size_kb:.0f} KB")
    print("\nTo play the video: open test_output.mp4")
else:
    print("Video creation failed")