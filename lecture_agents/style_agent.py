import json
import google.generativeai as genai

class StyleAgent:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def analyze(self, transcript_path):
        with open(transcript_path, 'r') as f:
            transcript = f.read()
        
        prompt = f"""Analyze this transcript and return ONLY JSON with: tone, pacing, formality_level(1-5), common_phrases(list of 5), sentence_structure, filler_style, how_they_frame_ideas, humor_level(1-5), audience_address, sample_narration.

Transcript: {transcript[:8000]}"""
        
        response = self.model.generate_content(prompt)
        text = response.text.strip()
        if text.startswith('```json'): text = text[7:]
        if text.endswith('```'): text = text[:-3]
        return json.loads(text)
    
    def save(self, style, path="style.json"):
        with open(path, 'w') as f:
            json.dump(style, f, indent=2)
        print(f"✅ Saved {path}")