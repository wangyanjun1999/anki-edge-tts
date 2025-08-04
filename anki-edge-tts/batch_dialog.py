"""
Batch TTS Dialog
User interface for batch audio generation
"""

import asyncio
from typing import List, Dict, Optional
from pathlib import Path

from aqt.qt import *
from aqt.utils import showInfo, showWarning, askUser
from aqt import mw
from anki.cards import Card
from anki.notes import Note

from .tts_generator import TTSGenerator
from .utils import get_config, save_config, has_audio_tags, extract_audio_files, remove_audio_tags, clean_text_for_tts

class BatchTTSDialog(QDialog):
    """Dialog for batch TTS generation"""
    
    def __init__(self, parent, selected_cards: Optional[List[int]] = None):
        super().__init__(parent)
        self.selected_cards = selected_cards or []
        self.tts_generator = TTSGenerator()
        self.config = get_config()
        
        self.setup_ui()
        self.setup_connections()
        self.load_cards_data()
        
    def setup_ui(self):
        """Setup user interface"""
        self.setWindowTitle("Edge TTS 批量生成语音")
        self.setMinimumSize(600, 500)
        
        layout = QVBoxLayout(self)
        
        # Cards selection section
        cards_group = QGroupBox("卡片选择")
        cards_layout = QVBoxLayout(cards_group)
        
        self.cards_info_label = QLabel("正在加载卡片信息...")
        cards_layout.addWidget(self.cards_info_label)
        
        # Field selection
        field_group = QGroupBox("字段设置")
        field_layout = QFormLayout(field_group)
        
        self.field_combo = QComboBox()
        field_layout.addRow("文本字段:", self.field_combo)
        
        # Voice selection
        voice_group = QGroupBox("语音设置")
        voice_layout = QFormLayout(voice_group)
        
        self.voice_combo = QComboBox()
        self.populate_voices()
        voice_layout.addRow("语音:", self.voice_combo)
        
        self.rate_combo = QComboBox()
        self.rate_combo.addItems(["-50%", "-30%", "-20%", "-10%", "0%", "+10%", "+20%", "+30%", "+50%"])
        self.rate_combo.setCurrentText(self.config.get('default_rate', '-20%'))
        voice_layout.addRow("语速:", self.rate_combo)
        
        # Options
        options_group = QGroupBox("选项")
        options_layout = QVBoxLayout(options_group)
        
        self.preserve_text_cb = QCheckBox("保留原文字")
        self.preserve_text_cb.setChecked(True)
        options_layout.addWidget(self.preserve_text_cb)
        
        self.overwrite_cb = QCheckBox("覆盖已存在的音频")
        self.overwrite_cb.setChecked(self.config.get('overwrite_existing', False))
        options_layout.addWidget(self.overwrite_cb)
        
        # Progress section
        progress_group = QGroupBox("进度")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        progress_layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("准备就绪")
        progress_layout.addWidget(self.status_label)
        
        # Log section
        log_group = QGroupBox("日志")
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.generate_btn = QPushButton("开始生成")
        self.generate_btn.setEnabled(False)
        button_layout.addWidget(self.generate_btn)
        
        self.cancel_btn = QPushButton("取消")
        button_layout.addWidget(self.cancel_btn)
        
        self.close_btn = QPushButton("关闭")
        button_layout.addWidget(self.close_btn)
        
        # Add all groups to main layout
        layout.addWidget(cards_group)
        layout.addWidget(field_group)
        layout.addWidget(voice_group)
        layout.addWidget(options_group)
        layout.addWidget(progress_group)
        layout.addWidget(log_group)
        layout.addLayout(button_layout)
        
    def setup_connections(self):
        """Setup signal connections"""
        self.generate_btn.clicked.connect(self.start_generation)
        self.cancel_btn.clicked.connect(self.cancel_generation)
        self.close_btn.clicked.connect(self.close)
        
        self.tts_generator.progress_updated.connect(self.update_progress)
        self.tts_generator.generation_completed.connect(self.generation_finished)
        
    def populate_voices(self):
        """Populate voice combo box"""
        voices = TTSGenerator.get_available_voices()
        
        for voice in voices:
            self.voice_combo.addItem(voice['display'], voice['name'])
        
        # Set default voice
        default_voice = self.config.get('default_voice', 'en-US-AndrewMultilingualNeural')
        index = self.voice_combo.findData(default_voice)
        if index >= 0:
            self.voice_combo.setCurrentIndex(index)
    
    def load_cards_data(self):
        """Load and display cards data"""
        try:
            if self.selected_cards:
                cards = [mw.col.get_card(card_id) for card_id in self.selected_cards]
            else:
                # Get all cards from current deck
                deck_id = mw.col.decks.current()['id']
                card_ids = mw.col.find_cards(f"did:{deck_id}")
                cards = [mw.col.get_card(card_id) for card_id in card_ids[:100]]  # Limit to 100
            
            self.cards_data = []
            field_names = set()
            
            for card in cards:
                note = card.note()
                card_data = {
                    'id': card.id,
                    'note_id': note.id,
                    'fields': dict(note.items())
                }
                self.cards_data.append(card_data)
                field_names.update(note.keys())
            
            # Update UI
            self.cards_info_label.setText(f"已选择 {len(self.cards_data)} 张卡片")
            
            # Populate field combo
            self.field_combo.clear()
            for field_name in sorted(field_names):
                self.field_combo.addItem(field_name)
            
            # Enable generate button if we have cards
            self.generate_btn.setEnabled(len(self.cards_data) > 0)
            
            self.log(f"加载了 {len(self.cards_data)} 张卡片")
            
        except Exception as e:
            self.log(f"加载卡片数据时出错: {str(e)}")
            showWarning(f"加载卡片数据时出错: {str(e)}")
    
    def start_generation(self):
        """Start TTS generation process"""
        if not self.cards_data:
            showWarning("没有可处理的卡片")
            return
        
        field_name = self.field_combo.currentText()
        if not field_name:
            showWarning("请选择文本字段")
            return
        
        voice = self.voice_combo.currentData()
        rate = self.rate_combo.currentText()
        
        # Save user preferences
        self.config['overwrite_existing'] = self.overwrite_cb.isChecked()
        self.config['preserve_text'] = self.preserve_text_cb.isChecked()
        save_config(self.config)
        
        # Prepare cards data with field values
        overwrite_existing = self.overwrite_cb.isChecked()
        cards_for_generation = []
        skipped_cards = 0
        
        for card_data in self.cards_data:
            text = card_data['fields'].get(field_name, '').strip()
            if text:
                # Check if audio already exists
                if has_audio_tags(text) and not overwrite_existing:
                    skipped_cards += 1
                    continue
                
                # Clean text for TTS generation
                clean_text = clean_text_for_tts(text)
                if clean_text:
                    cards_for_generation.append({
                        'id': card_data['id'],
                        'note_id': card_data['note_id'],
                        field_name: clean_text
                    })
        
        if skipped_cards > 0:
            self.log(f"跳过了 {skipped_cards} 张已有音频的卡片")
        
        if not cards_for_generation:
            if skipped_cards > 0:
                showWarning(f"所有卡片都已有音频。如需重新生成，请勾选'覆盖已存在的音频'选项")
            else:
                showWarning(f"所选字段 '{field_name}' 中没有找到文本内容")
            return
        
        # Update UI for generation
        self.generate_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("开始生成...")
        
        self.log(f"开始为 {len(cards_for_generation)} 张卡片生成语音")
        self.log(f"使用语音: {self.voice_combo.currentText()}")
        self.log(f"语速: {rate}")
        self.log(f"覆盖已存在音频: {'是' if overwrite_existing else '否'}")
        self.log(f"保留原文字: {'是' if self.preserve_text_cb.isChecked() else '否'}")
        
        # Start generation in thread
        self.generation_thread = GenerationThread(
            self.tts_generator, cards_for_generation, voice, field_name, rate
        )
        self.generation_thread.finished.connect(self.on_generation_finished)
        self.generation_thread.start()
    
    def cancel_generation(self):
        """Cancel ongoing generation"""
        if hasattr(self, 'generation_thread') and self.generation_thread.isRunning():
            self.generation_thread.terminate()
            self.generation_thread.wait()
            self.log("生成已取消")
            self.reset_ui()
    
    def update_progress(self, progress: int, message: str):
        """Update progress bar and status"""
        self.progress_bar.setValue(progress)
        self.status_label.setText(message)
    
    def generation_finished(self, success: bool, message: str):
        """Handle generation completion signal from TTS generator"""
        self.log(f"生成信号: {message}")
    
    def on_generation_finished(self):
        """Handle generation completion from thread"""
        results = self.generation_thread.results
        
        self.log(f"生成完成: 成功 {results['success']}, 失败 {results['failed']}")
        
        if results['errors']:
            self.log("错误详情:")
            for error in results['errors']:
                self.log(f"  - {error}")
        
        # Apply generated audio to cards
        if results['generated_files']:
            self.apply_audio_to_cards(results['generated_files'])
        
        self.reset_ui()
        
        # Show completion message
        message = f"生成完成!\n成功: {results['success']}\n失败: {results['failed']}"
        showInfo(message)
    
    def apply_audio_to_cards(self, generated_files: List[Dict]):
        """Apply generated audio files to cards"""
        try:
            field_name = self.field_combo.currentText()
            preserve_text = self.preserve_text_cb.isChecked()
            overwrite_existing = self.overwrite_cb.isChecked()
            
            for file_info in generated_files:
                card_id = file_info['card_id']
                file_path = file_info['file_path']
                filename = file_info['filename']
                
                # Get card and note
                card = mw.col.get_card(card_id)
                note = card.note()
                
                # Get current field content
                current_text = note[field_name]
                
                # Check if audio already exists
                existing_audio_files = extract_audio_files(current_text)
                
                if existing_audio_files and not overwrite_existing:
                    self.log(f"跳过卡片 {card_id}: 已存在音频且未选择覆盖")
                    continue
                
                # Copy audio file to media folder
                media_filename = mw.col.media.add_file(file_path)
                
                # Remove existing audio if overwriting
                if existing_audio_files and overwrite_existing:
                    # Remove old audio files from media folder
                    for old_file in existing_audio_files:
                        try:
                            mw.col.media.trash_files([old_file])
                            self.log(f"删除旧音频文件: {old_file}")
                        except Exception as e:
                            self.log(f"删除旧音频文件失败 {old_file}: {str(e)}")
                    
                    # Remove audio tags from text
                    text_without_audio = remove_audio_tags(current_text)
                else:
                    text_without_audio = current_text
                
                # Update note field
                if preserve_text and text_without_audio:
                    new_content = f"{text_without_audio}[sound:{media_filename}]"
                else:
                    new_content = f"[sound:{media_filename}]"
                
                note[field_name] = new_content
                note.flush()
                
            mw.col.save()
            self.log(f"已将 {len(generated_files)} 个音频文件添加到卡片中")
            
        except Exception as e:
            self.log(f"应用音频到卡片时出错: {str(e)}")
            showWarning(f"应用音频到卡片时出错: {str(e)}")
    
    def reset_ui(self):
        """Reset UI to initial state"""
        self.generate_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.status_label.setText("准备就绪")
    
    def log(self, message: str):
        """Add message to log"""
        self.log_text.append(f"[{QTime.currentTime().toString()}] {message}")
        self.log_text.ensureCursorVisible()


class GenerationThread(QThread):
    """Thread for running TTS generation"""
    
    def __init__(self, tts_generator, cards_data, voice, field_name, rate):
        super().__init__()
        self.tts_generator = tts_generator
        self.cards_data = cards_data
        self.voice = voice
        self.field_name = field_name
        self.rate = rate
        self.results = {}
    
    def run(self):
        """Run generation in thread"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            self.results = loop.run_until_complete(
                self.tts_generator.batch_generate(
                    self.cards_data, self.voice, self.field_name, self.rate
                )
            )
        except Exception as e:
            self.results = {
                'success': 0,
                'failed': len(self.cards_data),
                'errors': [f"Generation failed: {str(e)}"],
                'generated_files': []
            }
        finally:
            loop.close()