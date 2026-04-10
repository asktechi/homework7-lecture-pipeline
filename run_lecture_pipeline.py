#!/usr/bin/env python3
import os
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Import each agent individually
from lecture_agents.style_agent import StyleAgent
from lecture_agents.slide_description_agent import SlideDescriptionAgent
from lecture_agents.premise_agent import PremiseAgent
from lecture_agents.arc_agent import ArcAgent
from lecture_agents.narration_agent import NarrationAgent
from lecture_agents.audio_agent import AudioAgent
from lecture_agents.video_agent import VideoAgent

load_dotenv()

def main():
    print("\n" + "="*60)
    print("HOMEWORK 7: AGENTIC VIDEO LECTURE PIPELINE")
    print("="*60)
    
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("ERROR: Set GEMINI_API_KEY in .env file")
        sys.exit(1)
    
    pdf_path = Path("Lecture_17_AI_screenplays.pdf")
    if not pdf_path.exists():
        print(f"ERROR: {pdf_path} not found in current directory")
        print("Please place the PDF file in this folder")
        sys.exit(1)
    
    # Create project folder
    project_name = f"project_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    project_dir = Path("projects") / project_name
    project_dir.mkdir(parents=True, exist_ok=True)
    
    images_dir = project_dir / "slide_images"
    audio_dir = project_dir / "audio"
    temp_dir = project_dir / "temp"
    
    print(f"\nProject: {project_dir}")
    
    # Step 1: Style
    print("\n[1/7] Analyzing speaking style...")
    style_agent = StyleAgent(api_key)
    transcript_path = Path("lecture_transcript.txt")
    if transcript_path.exists():
        style = style_agent.analyze(transcript_path)
    else:
        print("  No transcript found, using default style")
        style = {
            "tone": "conversational", 
            "pacing": "moderate", 
            "formality_level": 3, 
            "common_phrases": ["So", "Let's look at", "Notice that", "What's interesting", "You see"],
            "sentence_structure": "elaborate_with_examples", 
            "filler_style": "minimal use of 'um' and 'uh'", 
            "how_they_frame_ideas": "examples first, then concepts",
            "humor_level": 2, 
            "audience_address": "you", 
            "sample_narration": "So let's think about this concept for a moment."
        }
    style_agent.save(style, "style.json")
    
    # Step 2: Slide descriptions
    print("\n[2/7] Processing slides...")
    slide_agent = SlideDescriptionAgent(api_key)
    num_slides = slide_agent.rasterize(pdf_path, images_dir)
    print(f"  Rasterized {num_slides} slides")
    slide_descriptions = slide_agent.process_all(images_dir)
    slide_agent.save(slide_descriptions, project_dir / "slide_description.json")
    
    # Step 3: Premise
    print("\n[3/7] Extracting premise...")
    premise_agent = PremiseAgent(api_key)
    premise = premise_agent.extract(slide_descriptions)
    premise_agent.save(premise, project_dir / "premise.json")
    
    # Step 4: Arc
    print("\n[4/7] Defining arc...")
    arc_agent = ArcAgent(api_key)
    arc = arc_agent.define(premise, slide_descriptions)
    arc_agent.save(arc, project_dir / "arc.json")
    
    # Step 5: Narrations
    print("\n[5/7] Generating narrations...")
    narration_agent = NarrationAgent(api_key)
    narrations = narration_agent.process_all(images_dir, style, premise, arc, slide_descriptions)
    narration_agent.save(narrations, project_dir / "slide_description_narration.json")
    
    # Step 6: Audio
    print("\n[6/7] Generating audio...")
    audio_agent = AudioAgent()
    audio_agent.process_all(narrations, audio_dir)
    
    # Step 7: Video
    print("\n[7/7] Assembling video...")
    video_agent = VideoAgent()
    output_video = Path(f"{pdf_path.stem}.mp4")
    success = video_agent.create_video(images_dir, audio_dir, output_video, temp_dir)
    
    if success:
        print(f"\n✅ SUCCESS! Video created: {output_video}")
    else:
        print("\n⚠️ Video assembly failed (ffmpeg may not be installed)")
        print("   Install ffmpeg: brew install ffmpeg")
        print("   The JSON files were still created successfully.")
    
    print("\n" + "="*60)
    print("OUTPUT FILES:")
    print(f"  - style.json")
    print(f"  - {project_dir}/slide_description.json")
    print(f"  - {project_dir}/premise.json")
    print(f"  - {project_dir}/arc.json")
    print(f"  - {project_dir}/slide_description_narration.json")
    print(f"  - {audio_dir}/ (MP3 files)")
    if success:
        print(f"  - {output_video}")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()