#!/usr/bin/env python3
"""Create audio files using simple tone generation (no external commands)."""

import wave
import struct
import math
from pathlib import Path

def create_simple_audio(output_path, duration_seconds=3, text="Test audio"):
    """Create a simple WAV file (then convert to MP3 if needed)."""
    
    # Parameters
    sample_rate = 44100
    frequency = 440  # A4 note
    
    # Create WAV file
    with wave.open(str(output_path).replace('.mp3', '.wav'), 'w') as wav:
        wav.setnchannels(1)  # Mono
        wav.setsampwidth(2)  # 2 bytes per sample
        wav.setframerate(sample_rate)
        
        # Generate sine wave
        frames = []
        for i in range(int(sample_rate * duration_seconds)):
            value = int(32767 * math.sin(2 * math.pi * frequency * i / sample_rate))
            frames.append(struct.pack('<h', value))
        
        wav.writeframes(b''.join(frames))
    
    print(f"  Created: {output_path.name}")
    return True

def main():
    print("\n" + "="*50)
    print("CREATING AUDIO FILES")
    print("="*50)
    
    # Find the latest project
    projects_dir = Path("projects")
    projects = sorted(projects_dir.glob("project_*"))
    
    if not projects:
        print("No project found. Run run_simple.py first.")
        return
    
    latest_project = projects[-1]
    audio_dir = latest_project / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\nProject: {latest_project.name}")
    print(f"Audio dir: {audio_dir}")
    
    # Create audio files
    narrations = [
        "This is test narration for slide 1. The AI video pipeline is working correctly.",
        "This is test narration for slide 2. We are testing the audio generation for each slide.",
        "This is test narration for slide 3. The pipeline creates narration for every slide in sequence.",
        "This is test narration for slide 4. Once complete, we combine everything into a single video file."
    ]
    
    for i, narration in enumerate(narrations, 1):
        audio_path = audio_dir / f"slide_{i:03d}.wav"  # Use WAV instead of MP3
        duration = max(3, len(narration) / 15)  # Rough estimate: 15 chars per second
        create_simple_audio(audio_path, duration, narration)
    
    print(f"\n✅ Created {len(narrations)} audio files in {audio_dir}")
    
    # List the files
    print("\nFiles created:")
    for f in sorted(audio_dir.glob("*.wav")):
        print(f"  {f.name}")

if __name__ == "__main__":
    main()