import json
import google.generativeai as genai

class PremiseAgent:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def extract(self, slide_descriptions):
        slides_text = ""
        for s in slide_descriptions.get('slides', []):
            slides_text += f"Slide {s.get('title', '')}: {s.get('summary', '')[:100]}\n"
        
        prompt = f"""From these slides, extract the lecture premise. Return ONLY JSON with: thesis, scope, learning_objectives(list of 4), audience_level, prerequisite_knowledge, key_takeaways(list of 4), overall_purpose.

Slides: {slides_text}"""
        
        response = self.model.generate_content(prompt)
        text = response.text.strip()
        if text.startswith('```json'): text = text[7:]
        if text.endswith('```'): text = text[:-3]
        return json.loads(text)
    
    def save(self, data, path):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"✅ Saved {path}")