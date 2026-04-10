import json
import base64
from pathlib import Path
import google.generativeai as genai

class NarrationAgent:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-pro')
    
    def _to_base64(self, path):
        with open(path, 'rb') as f:
            return base64.b64encode(f.read()).decode()
    
    def generate(self, slide_num, img_path, style, premise, arc, slide_desc, prev_narrations):
        is_title = (slide_num == 1)
        
        prev_context = ""
        if prev_narrations:
            prev_context = "Previous: " + prev_narrations[-1][:200]
        
        title_instruction = """TITLE SLIDE: Introduce yourself as the instructor. Say: "Hi everyone, I'm [Name], and today we're going to learn about..." Give a 2-sentence overview.""" if is_title else "Continue naturally. Do NOT re-introduce yourself."
        
        prompt = f"""Write spoken narration in this style:
Style: {style.get('tone', 'conversational')}, phrases: {style.get('common_phrases', [])[:3]}
Premise: {premise.get('thesis', '')[:100]}
Slide: {slide_desc.get('title', '')} - {slide_desc.get('summary', '')}
{title_instruction}
{prev_context}

Write natural narration (20-40 seconds). Return ONLY the script text."""
        
        img_b64 = self._to_base64(img_path)
        response = self.model.generate_content([prompt, {"mime_type": "image/png", "data": img_b64}])
        
        narration = response.text.strip()
        if narration.startswith('```'):
            narration = narration.split('\n')[1:-1]
            narration = '\n'.join(narration)
        return narration
    
    def process_all(self, images_dir, style, premise, arc, slide_descriptions):
        results = []
        prev_narrations = []
        slides_data = slide_descriptions.get('slides', [])
        
        for i, img_path in enumerate(sorted(Path(images_dir).glob("slide_*.png")), 1):
            slide_desc = slides_data[i-1] if i-1 < len(slides_data) else {}
            narration = self.generate(i, img_path, style, premise, arc, slide_desc, prev_narrations)
            results.append({"slide_number": i, "description": slide_desc, "narration": narration})
            prev_narrations.append(narration)
        
        return {"total_slides": len(results), "slides": results}
    
    def save(self, data, path):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"✅ Saved {path}")