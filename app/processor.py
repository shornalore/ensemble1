import os
import subprocess
import uuid
from pathlib import Path
from music21 import converter, note, stream
from fastapi import HTTPException

class SheetMusicProcessor:
    def __init__(self):
        self.audiveris_path = "/app/audiveris/audiveris-5.3.3.jar"
        self.output_dir = Path("/tmp/results")
        self.output_dir.mkdir(exist_ok=True)
        
    async def process_upload(self, file_content: bytes) -> dict:
        """Process uploaded sheet music"""
        # Create unique processing ID
        process_id = str(uuid.uuid4())
        process_dir = self.output_dir / process_id
        process_dir.mkdir()
        
        try:
            # Save uploaded file
            input_path = process_dir / "input.png"
            with open(input_path, "wb") as f:
                f.write(file_content)
            
            # Run Audiveris OMR
            musicxml_path = await self._run_audiveris(input_path, process_dir)
            
            if not musicxml_path:
                raise HTTPException(500, "OMR processing failed")
            
            # Parse and annotate score
            score = self._parse_and_annotate(musicxml_path)
            
            # Generate outputs
            return {
                "midi": self._generate_midi(score, process_dir),
                "annotated_score": self._generate_annotated_score(score, process_dir),
                "musicxml": musicxml_path,
                "process_id": process_id
            }
        except Exception as e:
            # Cleanup on error
            self._cleanup(process_id)
            raise HTTPException(500, f"Processing error: {str(e)}")
    
    async def _run_audiveris(self, image_path: Path, output_dir: Path) -> Path:
        """Process image with Audiveris OMR"""
        try:
            result = subprocess.run(
                ["java", "-jar", self.audiveris_path, 
                 "-batch", "--export", "--output", str(output_dir),
                 str(image_path)],
                capture_output=True,
                text=True,
                timeout=120  # 2 minute timeout
            )
            
            if result.returncode != 0:
                return None
            
            # Find generated MusicXML
            for file in output_dir.iterdir():
                if file.suffix in [".mxl", ".xml"]:
                    return file
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return None
        return None
    
    def _parse_and_annotate(self, xml_path: Path) -> stream.Score:
        """Parse MusicXML and add note annotations"""
        score = converter.parse(xml_path)
        
        # Add note names as annotations
        for element in score.recurse():
            if isinstance(element, note.Note):
                element.addLyric(f"{element.pitch.nameWithOctave}")
        
        return score
    
    def _generate_midi(self, score: stream.Score, output_dir: Path) -> str:
        """Generate MIDI file from score"""
        midi_path = output_dir / "output.mid"
        score.write("midi", midi_path)
        return str(midi_path)
    
    def _generate_annotated_score(self, score: stream.Score, output_dir: Path) -> str:
        """Generate annotated sheet music image"""
        img_path = output_dir / "annotated.png"
        
        # Use music21's built-in musicxml.png writer
        score.write("musicxml.png", img_path)
        return str(img_path)
    
    def get_results(self, process_id: str) -> Path:
        """Get processing directory for results"""
        return self.output_dir / process_id
    
    def _cleanup(self, process_id: str):
        """Cleanup processing directory"""
        try:
            (self.output_dir / process_id).rmdir()
        except:
            pass
