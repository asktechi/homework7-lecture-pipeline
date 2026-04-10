#!/usr/bin/env python3
"""Simple test pipeline - creates a basic video from 4 test slides."""

import os
import subprocess
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from PIL import Image, ImageDraw

load_dotenv()

def create_test_slides(output_dir, num_slides=4):
    """Create simple test slide images."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    for i in range(1, num_slides + 1):
        img = Image.new('RGB', (1920, 1080), color=(20, 30, 50))
        draw = ImageDraw.Draw(img)
        
        # Draw title
        draw.text((960, 400), f"Test Slide {i}", fill=(255, 140, 66), anchor="mm")
        draw.text((960, 500), f"This is slide {i} of {num_slides}", fill=(200, 200, 200), anchor="mm")
        
        img.save(output_dir / f"slide_{i:03d}.png")
        print(f"  Created: slide_{i:03d}.png")
    
    return num_slides

def create_audio_files(audio_dir, num_slides=4):
    """Create audio files using macOS say command."""
    audio_dir = Path(audio_dir)
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    narrations = [
        "This is test narration for slide 1. The AI video pipeline is working correctly.",
        "This is test narration for slide 2. We are testing the audio generation for each slide.",
        "This is test narration for slide 3. The pipeline creates narration for every slide in sequence.",
        "This is test narration for slide 4. Once complete, we combine everything into a single video file."
    ]
    
    for i in range(1, num_slides + 1):
        audio_path = audio_dir / f"slide_{i:03d}.mp3"
        narration = narrations[i-1] if i-1 < len(narrations) else f"Narration for slide {i}"
        
        cmd = ['say', '-o', str(audio_path), '--data-format=LEF32@22050', narration]
        result = subprocess.run(cmd, capture_output=True)
        
        if audio_path.exists():
            print(f"  Created: {audio_path.name}")
        else:
            print(f"  Failed: {audio_path.name}")
    
    return num_slides

def main():
    print("\n" + "="*60)
    print("HOMEWORK 7: SIMPLE TEST PIPELINE")
    print("="*60)
    
    # Create project folder
    project_name = f"project_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    project_dir = Path("projects") / project_name
    project_dir.mkdir(parents=True, exist_ok=True)
    
    images_dir = project_dir / "slide_images"
    audio_dir = project_dir / "audio"
    
    print(f"\nProject: {project_dir}")
    
    # Create test slides
    print("\n[1/3] Creating test slides...")
    num_slides = create_test_slides(images_dir, 4)
    
    # Create audio files
    print("\n[2/3] Creating audio files...")
    create_audio_files(audio_dir, num_slides)
    
    print("\n[3/3] Verifying files...")
    print(f"  Images: {len(list(images_dir.glob('*.png')))} files")
    print(f"  Audio: {len(list(audio_dir.glob('*.mp3')))} files")
    
    print("\n" + "="*60)
    print("✅ TEST COMPLETE!")
    print(f"   Slides: {images_dir}")
    print(f"   Audio: {audio_dir}")
    print("\n   Next step: Run python3 create_video.py")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()