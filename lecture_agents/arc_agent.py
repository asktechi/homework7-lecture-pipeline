import json
import google.generativeai as genai

class ArcAgent:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def define(self, premise, slide_descriptions):
        slides_list = [s.get('title', '') for s in slide_descriptions.get('slides', [])]
        
        prompt = f"""Premise: {premise.get('thesis', '')}
Slides: {slides_list}

Define narrative arc. Return ONLY JSON with: flow, phases(list with phase_number, name, slides_in_phase, phase_purpose), how_ideas_build, climax_or_turning_point, conclusion_approach, coherence_notes."""
        
        response = self.model.generate_content(prompt)
        text = response.text.strip()
        if text.startswith('```json'): text = text[7:]
        if text.endswith('```'): text = text[:-3]
        return json.loads(text)
    
    def save(self, data, path):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"✅ Saved {path}")