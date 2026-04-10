import json
import base64
from pathlib import Path
import google.generativeai as genai
from pdf2image import convert_from_path

class SlideDescriptionAgent:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-pro')
    
    def rasterize(self, pdf_path, output_dir):
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        images = convert_from_path(pdf_path, dpi=150)
        for i, img in enumerate(images, 1):
            img.save(output_dir / f"slide_{i:03d}.png", "PNG")
        return len(images)
    
    def _to_base64(self, path):
        with open(path, 'rb') as f:
            return base64.b64encode(f.read()).decode()
    
    def describe(self, img_path, prev_descriptions):
        context = ""
        if prev_descriptions:
            context = "Previous slides:\n" + "\n".join([f"- {d.get('title', '')}" for d in prev_descriptions[-3:]])
        
        prompt = f"""{context}
        
        Describe this slide. Return ONLY JSON with: title, content_type, key_points(list of 3-5), visual_elements, summary, transition_from_previous."""
        
        img_b64 = self._to_base64(img_path)
        response = self.model.generate_content([prompt, {"mime_type": "image/png", "data": img_b64}])
        
        text = response.text.strip()
        if text.startswith('```json'): text = text[7:]
        if text.endswith('```'): text = text[:-3]
        return json.loads(text)
    
    def process_all(self, images_dir):
        descriptions = []
        for img_path in sorted(Path(images_dir).glob("slide_*.png")):
            desc = self.describe(img_path, descriptions)
            descriptions.append(desc)
        return {"total_slides": len(descriptions), "slides": descriptions}
    
    def save(self, data, path):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"✅ Saved {path}")