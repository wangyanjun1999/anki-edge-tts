"""
Batch Audio Delete Dialog
User interface for batch audio deletion
"""

from typing import List, Dict, Optional
from pathlib import Path

from aqt.qt import *
from aqt.utils import showInfo, showWarning, askUser
from aqt import mw
from anki.cards import Card
from anki.notes import Note

from .utils import get_config, save_config, has_audio_tags, extract_audio_files, remove_audio_tags

class BatchDeleteDialog(QDialog):
    """Dialog for batch audio deletion"""
    
    def __init__(self, parent, selected_cards: Optional[List[int]] = None):
        super().__init__(parent)
        self.selected_cards = selected_cards or []
        self.config = get_config()
        
        self.setup_ui()
        self.setup_connections()
        self.load_cards_data()
        
    def setup_ui(self):
        """Setup user interface"""
        self.setWindowTitle("批量删除音频")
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
        field_layout.addRow("目标字段:", self.field_combo)
        
        # Options
        options_group = QGroupBox("删除选项")
        options_layout = QVBoxLayout(options_group)
        
        self.preserve_text_cb = QCheckBox("保留原文字（仅删除音频标签）")
        self.preserve_text_cb.setChecked(True)
        options_layout.addWidget(self.preserve_text_cb)
        
        self.delete_files_cb = QCheckBox("同时删除音频文件")
        self.delete_files_cb.setChecked(True)
        options_layout.addWidget(self.delete_files_cb)
        
        # Preview section
        preview_group = QGroupBox("预览")
        preview_layout = QVBoxLayout(preview_group)
        
        self.preview_btn = QPushButton("预览删除操作")
        preview_layout.addWidget(self.preview_btn)
        
        self.preview_text = QTextEdit()
        self.preview_text.setMaximumHeight(120)
        self.preview_text.setReadOnly(True)
        preview_layout.addWidget(self.preview_text)
        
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
        
        self.delete_btn = QPushButton("开始删除")
        self.delete_btn.setEnabled(False)
        self.delete_btn.setStyleSheet("QPushButton { background-color: #d32f2f; color: white; }")
        button_layout.addWidget(self.delete_btn)
        
        self.cancel_btn = QPushButton("取消")
        button_layout.addWidget(self.cancel_btn)
        
        self.close_btn = QPushButton("关闭")
        button_layout.addWidget(self.close_btn)
        
        # Add all groups to main layout
        layout.addWidget(cards_group)
        layout.addWidget(field_group)
        layout.addWidget(options_group)
        layout.addWidget(preview_group)
        layout.addWidget(progress_group)
        layout.addWidget(log_group)
        layout.addLayout(button_layout)
        
    def setup_connections(self):
        """Setup signal connections"""
        self.delete_btn.clicked.connect(self.start_deletion)
        self.preview_btn.clicked.connect(self.preview_deletion)
        self.cancel_btn.clicked.connect(self.close)
        self.close_btn.clicked.connect(self.close)
        
        self.field_combo.currentTextChanged.connect(self.on_field_changed)
        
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
            
            # Enable delete button if we have cards
            self.delete_btn.setEnabled(len(self.cards_data) > 0)
            
            self.log(f"加载了 {len(self.cards_data)} 张卡片")
            
        except Exception as e:
            self.log(f"加载卡片数据时出错: {str(e)}")
            showWarning(f"加载卡片数据时出错: {str(e)}")
    
    def on_field_changed(self):
        """Handle field selection change"""
        self.preview_text.clear()
    
    def preview_deletion(self):
        """Preview what will be deleted"""
        if not self.cards_data:
            showWarning("没有可处理的卡片")
            return
        
        field_name = self.field_combo.currentText()
        if not field_name:
            showWarning("请选择目标字段")
            return
        
        # Analyze cards with audio
        cards_with_audio = []
        total_audio_files = []
        
        for card_data in self.cards_data:
            text = card_data['fields'].get(field_name, '').strip()
            if text and has_audio_tags(text):
                audio_files = extract_audio_files(text)
                cards_with_audio.append({
                    'card_id': card_data['id'],
                    'audio_files': audio_files,
                    'original_text': text
                })
                total_audio_files.extend(audio_files)
        
        # Display preview
        preview_text = f"预览删除操作:\n\n"
        preview_text += f"• 总卡片数: {len(self.cards_data)}\n"
        preview_text += f"• 包含音频的卡片: {len(cards_with_audio)}\n"
        preview_text += f"• 将删除的音频文件数: {len(total_audio_files)}\n\n"
        
        if cards_with_audio:
            preview_text += "包含音频的卡片详情:\n"
            for i, card_info in enumerate(cards_with_audio[:5]):  # Show first 5
                preview_text += f"  卡片 {card_info['card_id']}: {len(card_info['audio_files'])} 个音频文件\n"
            
            if len(cards_with_audio) > 5:
                preview_text += f"  ... 还有 {len(cards_with_audio) - 5} 张卡片\n"
        else:
            preview_text += "没有找到包含音频的卡片。\n"
        
        self.preview_text.setPlainText(preview_text)
        self.log(f"预览完成: 找到 {len(cards_with_audio)} 张包含音频的卡片")
    
    def start_deletion(self):
        """Start audio deletion process"""
        if not self.cards_data:
            showWarning("没有可处理的卡片")
            return
        
        field_name = self.field_combo.currentText()
        if not field_name:
            showWarning("请选择目标字段")
            return
        
        # Confirm deletion
        reply = askUser(
            "确认删除操作？\n\n"
            "此操作将删除选中卡片指定字段中的所有音频标签。\n"
            "如果选择了删除音频文件，相关的���频文件也会被删除。\n\n"
            "此操作无法撤销！",
            title="确认删除"
        )
        
        if not reply:
            return
        
        # Save user preferences
        preserve_text = self.preserve_text_cb.isChecked()
        delete_files = self.delete_files_cb.isChecked()
        
        # Update UI for deletion
        self.delete_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("开始删除...")
        
        self.log(f"开始删除音频...")
        self.log(f"目标字段: {field_name}")
        self.log(f"保留原文字: {'是' if preserve_text else '否'}")
        self.log(f"删除音频文件: {'是' if delete_files else '否'}")
        
        # Perform deletion
        self.perform_deletion(field_name, preserve_text, delete_files)
    
    def perform_deletion(self, field_name: str, preserve_text: bool, delete_files: bool):
        """Perform the actual deletion"""
        try:
            deleted_count = 0
            deleted_files = []
            errors = []
            
            total_cards = len(self.cards_data)
            
            for i, card_data in enumerate(self.cards_data):
                try:
                    text = card_data['fields'].get(field_name, '').strip()
                    
                    if text and has_audio_tags(text):
                        # Get card and note
                        card = mw.col.get_card(card_data['id'])
                        note = card.note()
                        
                        # Extract audio files before deletion
                        audio_files = extract_audio_files(text)
                        
                        # Delete audio files if requested
                        if delete_files and audio_files:
                            for audio_file in audio_files:
                                try:
                                    mw.col.media.trash_files([audio_file])
                                    deleted_files.append(audio_file)
                                    self.log(f"删除音频文件: {audio_file}")
                                except Exception as e:
                                    error_msg = f"删除音频文件失败 {audio_file}: {str(e)}"
                                    errors.append(error_msg)
                                    self.log(error_msg)
                        
                        # Update note field
                        if preserve_text:
                            # Remove only audio tags, keep text
                            new_content = remove_audio_tags(text)
                        else:
                            # Clear the entire field
                            new_content = ""
                        
                        note[field_name] = new_content
                        note.flush()
                        deleted_count += 1
                        
                        self.log(f"处理卡片 {card_data['id']}: 删除了 {len(audio_files)} 个音频标签")
                    
                    # Update progress
                    progress = int((i + 1) / total_cards * 100)
                    self.progress_bar.setValue(progress)
                    self.status_label.setText(f"处理中... ({i + 1}/{total_cards})")
                    
                    # Process events to keep UI responsive
                    QApplication.processEvents()
                    
                except Exception as e:
                    error_msg = f"处理卡片 {card_data['id']} 时出错: {str(e)}"
                    errors.append(error_msg)
                    self.log(error_msg)
            
            # Save changes
            mw.col.save()
            
            # Show results
            self.log(f"删除完成!")
            self.log(f"处理的卡片数: {deleted_count}")
            self.log(f"删除的音频文件数: {len(deleted_files)}")
            
            if errors:
                self.log(f"错误数: {len(errors)}")
                for error in errors[:5]:  # Show first 5 errors
                    self.log(f"  - {error}")
                if len(errors) > 5:
                    self.log(f"  ... 还有 {len(errors) - 5} 个错误")
            
            # Reset UI
            self.reset_ui()
            
            # Show completion message
            message = f"删除完成!\n\n"
            message += f"处理的卡片数: {deleted_count}\n"
            message += f"删除的音频文件数: {len(deleted_files)}\n"
            if errors:
                message += f"错误数: {len(errors)}"
            
            showInfo(message)
            
        except Exception as e:
            self.log(f"删除过程中出现严重错误: {str(e)}")
            showWarning(f"删除过程中出现严重错误: {str(e)}")
            self.reset_ui()
    
    def reset_ui(self):
        """Reset UI to initial state"""
        self.delete_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.status_label.setText("准备就绪")
    
    def log(self, message: str):
        """Add message to log"""
        self.log_text.append(f"[{QTime.currentTime().toString()}] {message}")
        self.log_text.ensureCursorVisible()