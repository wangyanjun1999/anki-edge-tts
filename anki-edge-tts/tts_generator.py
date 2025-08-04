"""
TTS Generator Module
Handles Edge TTS audio generation
"""

import asyncio
import os
import hashlib
import tempfile
from pathlib import Path
from typing import List, Dict, Optional, Callable
import logging

try:
    import edge_tts
except ImportError:
    edge_tts = None

from aqt.qt import *
from aqt.utils import showWarning
from anki.cards import Card
from anki.notes import Note

class TTSGenerator(QObject):
    """TTS Generator using Microsoft Edge TTS"""
    
    # Signals for progress updates
    progress_updated = pyqtSignal(int, str)  # progress, message
    generation_completed = pyqtSignal(bool, str)  # success, message
    
    def __init__(self):
        super().__init__()
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Setup logging"""
        logger = logging.getLogger('EdgeTTS')
        logger.setLevel(logging.INFO)
        
        # Create file handler
        log_dir = Path(__file__).parent / "logs"
        log_dir.mkdir(exist_ok=True)
        
        handler = logging.FileHandler(log_dir / "edge_tts.log")
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    async def generate_audio(self, text: str, voice: str, output_path: str, rate: str = "-20%") -> bool:
        """Generate audio from text using Edge TTS"""
        if not edge_tts:
            self.logger.error("edge_tts module not available")
            return False
            
        try:
            # Fix rate format - edge_tts doesn't accept "0%", use "+0%" or None
            if rate == "0%":
                rate = "+0%"
            elif rate and not rate.startswith(('+', '-')):
                rate = f"+{rate}"
            
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            await communicate.save(output_path)
            
            # Verify file was created and has content
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                self.logger.info(f"Successfully generated audio: {output_path}")
                return True
            else:
                self.logger.error(f"Generated file is empty or doesn't exist: {output_path}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error generating audio: {e}")
            return False
    
    def generate_filename(self, text: str) -> str:
        """Generate unique filename based on text hash"""
        hash_object = hashlib.sha256(text.encode('utf-8'))
        return hash_object.hexdigest()[:16]  # Use first 16 chars
    
    async def batch_generate(self, cards_data: List[Dict], voice: str, 
                           field_name: str, rate: str = "-20%",
                           progress_callback: Optional[Callable] = None) -> Dict:
        """
        Batch generate audio for multiple cards
        
        Args:
            cards_data: List of card data dictionaries
            voice: Voice to use for TTS
            field_name: Field name containing text to convert
            rate: Speech rate
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dictionary with results
        """
        results = {
            'success': 0,
            'failed': 0,
            'errors': [],
            'generated_files': []
        }
        
        total_cards = len(cards_data)
        
        for i, card_data in enumerate(cards_data):
            try:
                # Extract text from specified field
                text = card_data.get(field_name, '').strip()
                if not text:
                    results['failed'] += 1
                    results['errors'].append(f"Card {card_data.get('id', 'unknown')}: Empty text field")
                    continue
                
                # Generate filename
                filename = self.generate_filename(text)
                
                # Create temporary file path
                temp_dir = Path(tempfile.gettempdir()) / "anki_edge_tts"
                temp_dir.mkdir(exist_ok=True)
                output_path = temp_dir / f"{filename}.mp3"
                
                # Generate audio
                success = await self.generate_audio(text, voice, str(output_path), rate)
                
                if success:
                    results['success'] += 1
                    results['generated_files'].append({
                        'card_id': card_data.get('id'),
                        'text': text,
                        'file_path': str(output_path),
                        'filename': f"{filename}.mp3"
                    })
                else:
                    results['failed'] += 1
                    results['errors'].append(f"Card {card_data.get('id', 'unknown')}: TTS generation failed")
                
                # Update progress
                progress = int((i + 1) / total_cards * 100)
                message = f"处理中... ({i + 1}/{total_cards})"
                
                if progress_callback:
                    progress_callback(progress, message)
                
                self.progress_updated.emit(progress, message)
                
            except Exception as e:
                results['failed'] += 1
                error_msg = f"Card {card_data.get('id', 'unknown')}: {str(e)}"
                results['errors'].append(error_msg)
                self.logger.error(error_msg)
        
        return results
    
    @staticmethod
    def get_available_voices() -> List[Dict]:
        """Get list of available Edge TTS voices"""
        if not edge_tts:
            return []
            
        try:
            # This is a simplified list - in practice you'd get this from edge_tts
            voices = [
                {"name": "en-US-AndrewMultilingualNeural", "display": "English (US) - Andrew"},
                {"name": "en-GB-RyanNeural", "display": "English (UK) - Ryan"},
                {"name": "zh-CN-XiaoxiaoNeural", "display": "中文 - 晓晓"},
                {"name": "zh-CN-YunxiNeural", "display": "中文 - 云希"},
                {"name": "ja-JP-NanamiNeural", "display": "日本語 - Nanami"},
                {"name": "ko-KR-SunHiNeural", "display": "한국어 - SunHi"},
                {"name": "fr-FR-DeniseNeural", "display": "Français - Denise"},
                {"name": "de-DE-KatjaNeural", "display": "Deutsch - Katja"},
                {"name": "es-ES-ElviraNeural", "display": "Español - Elvira"},
            ]
            return voices
        except Exception:
            return []