import subprocess
from pathlib import Path
from tqdm import tqdm

class AudioAgent:
    def text_to_speech(self, text, output_path):
        try:
            cmd = ['say', '-o', str(output_path), '--data-format=LEF32@22050', text]
            subprocess.run(cmd, capture_output=True, check=True)
            return True
        except:
            duration = max(3, len(text.split()) / 2.5)
            try:
                from pydub import AudioSegment
                silent = AudioSegment.silent(duration=int(duration * 1000))
                silent.export(output_path, format="mp3")
            except:
                with open(output_path, 'wb') as f:
                    f.write(b'')
            return False
    
    def process_all(self, narrations_data, audio_dir):
        audio_dir = Path(audio_dir)
        audio_dir.mkdir(parents=True, exist_ok=True)
        
        for slide in tqdm(narrations_data.get('slides', []), desc="Audio"):
            audio_path = audio_dir / f"slide_{slide['slide_number']:03d}.mp3"
            self.text_to_speech(slide['narration'], audio_path)
        
        return list(audio_dir.glob("*.mp3"))