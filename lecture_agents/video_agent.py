import subprocess
from pathlib import Path
from tqdm import tqdm

class VideoAgent:
    def _get_duration(self, audio_path):
        try:
            cmd = ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', str(audio_path)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            return float(result.stdout.strip())
        except:
            return 5.0
    
    def _create_segment(self, image_path, audio_path, output_path):
        duration = max(self._get_duration(audio_path), 2.0)
        cmd = ['ffmpeg', '-y', '-loop', '1', '-i', str(image_path), '-i', str(audio_path), '-c:v', 'libx264', '-t', str(duration), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', '-vf', 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2', str(output_path)]
        try:
            subprocess.run(cmd, capture_output=True, check=True)
            return True
        except:
            return False
    
    def create_video(self, images_dir, audio_dir, output_path, temp_dir):
        images_dir = Path(images_dir)
        audio_dir = Path(audio_dir)
        temp_dir = Path(temp_dir)
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        images = sorted(images_dir.glob("slide_*.png"))
        audios = sorted(audio_dir.glob("slide_*.mp3"))
        
        segments = []
        for i, (img, aud) in enumerate(tqdm(zip(images, audios), desc="Segments")):
            seg_path = temp_dir / f"seg_{i:03d}.mp4"
            if self._create_segment(img, aud, seg_path):
                segments.append(seg_path)
        
        if not segments:
            return False
        
        concat_file = temp_dir / "concat.txt"
        with open(concat_file, 'w') as f:
            for seg in segments:
                f.write(f"file '{seg.absolute()}'\n")
        
        cmd = ['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', str(concat_file), '-c', 'copy', str(output_path)]
        try:
            subprocess.run(cmd, capture_output=True, check=True)
            return True
        except:
            return False