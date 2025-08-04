"""
Configuration Dialog
Settings interface for Edge TTS plugin
"""

from aqt.qt import *
from aqt.utils import showInfo
from .tts_generator import TTSGenerator
from .utils import get_config, save_config

class ConfigDialog(QDialog):
    """Configuration dialog for Edge TTS settings"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.config = get_config()
        self.setup_ui()
        self.load_settings()
        
    def setup_ui(self):
        """Setup user interface"""
        self.setWindowTitle("Edge TTS 设置")
        self.setMinimumSize(400, 300)
        
        layout = QVBoxLayout(self)
        
        # Default voice settings
        voice_group = QGroupBox("默认语音设置")
        voice_layout = QFormLayout(voice_group)
        
        self.voice_combo = QComboBox()
        self.populate_voices()
        voice_layout.addRow("默认语音:", self.voice_combo)
        
        self.rate_combo = QComboBox()
        self.rate_combo.addItems(["-50%", "-30%", "-20%", "-10%", "+0%", "+10%", "+20%", "+30%", "+50%"])
        voice_layout.addRow("默认语速:", self.rate_combo)
        
        # Audio settings
        audio_group = QGroupBox("音频设置")
        audio_layout = QFormLayout(audio_group)
        
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["标准", "高质量"])
        audio_layout.addRow("音频质量:", self.quality_combo)
        
        # Behavior settings
        behavior_group = QGroupBox("行为设置")
        behavior_layout = QVBoxLayout(behavior_group)
        
        self.preserve_text_cb = QCheckBox("默认保留原文字")
        behavior_layout.addWidget(self.preserve_text_cb)
        
        self.auto_play_cb = QCheckBox("生成后自动播放")
        behavior_layout.addWidget(self.auto_play_cb)
        
        self.show_progress_cb = QCheckBox("显示详细进度")
        behavior_layout.addWidget(self.show_progress_cb)
        
        # Advanced settings
        advanced_group = QGroupBox("高级设置")
        advanced_layout = QFormLayout(advanced_group)
        
        self.max_concurrent_spin = QSpinBox()
        self.max_concurrent_spin.setRange(1, 10)
        self.max_concurrent_spin.setValue(3)
        advanced_layout.addRow("最大并发数:", self.max_concurrent_spin)
        
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(10, 120)
        self.timeout_spin.setValue(30)
        self.timeout_spin.setSuffix(" 秒")
        advanced_layout.addRow("超时时间:", self.timeout_spin)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        self.reset_btn = QPushButton("重置为默认")
        self.reset_btn.clicked.connect(self.reset_to_defaults)
        button_layout.addWidget(self.reset_btn)
        
        # Add all groups to main layout
        layout.addWidget(voice_group)
        layout.addWidget(audio_group)
        layout.addWidget(behavior_group)
        layout.addWidget(advanced_group)
        layout.addLayout(button_layout)
    
    def populate_voices(self):
        """Populate voice combo box"""
        voices = TTSGenerator.get_available_voices()
        
        for voice in voices:
            self.voice_combo.addItem(voice['display'], voice['name'])
    
    def load_settings(self):
        """Load current settings into UI"""
        # Voice settings
        default_voice = self.config.get('default_voice', 'en-US-AndrewMultilingualNeural')
        index = self.voice_combo.findData(default_voice)
        if index >= 0:
            self.voice_combo.setCurrentIndex(index)
        
        default_rate = self.config.get('default_rate', '-20%')
        index = self.rate_combo.findText(default_rate)
        if index >= 0:
            self.rate_combo.setCurrentIndex(index)
        
        # Audio settings
        quality = self.config.get('audio_quality', '标准')
        index = self.quality_combo.findText(quality)
        if index >= 0:
            self.quality_combo.setCurrentIndex(index)
        
        # Behavior settings
        self.preserve_text_cb.setChecked(self.config.get('preserve_text', True))
        self.auto_play_cb.setChecked(self.config.get('auto_play', False))
        self.show_progress_cb.setChecked(self.config.get('show_progress', True))
        
        # Advanced settings
        self.max_concurrent_spin.setValue(self.config.get('max_concurrent', 3))
        self.timeout_spin.setValue(self.config.get('timeout', 30))
    
    def save_settings(self):
        """Save settings to config"""
        self.config.update({
            'default_voice': self.voice_combo.currentData(),
            'default_rate': self.rate_combo.currentText(),
            'audio_quality': self.quality_combo.currentText(),
            'preserve_text': self.preserve_text_cb.isChecked(),
            'auto_play': self.auto_play_cb.isChecked(),
            'show_progress': self.show_progress_cb.isChecked(),
            'max_concurrent': self.max_concurrent_spin.value(),
            'timeout': self.timeout_spin.value()
        })
        
        save_config(self.config)
        showInfo("设置已保存")
        self.accept()
    
    def reset_to_defaults(self):
        """Reset all settings to defaults"""
        # Voice settings
        index = self.voice_combo.findData('en-US-AndrewMultilingualNeural')
        if index >= 0:
            self.voice_combo.setCurrentIndex(index)
        
        index = self.rate_combo.findText('-20%')
        if index >= 0:
            self.rate_combo.setCurrentIndex(index)
        
        # Audio settings
        self.quality_combo.setCurrentIndex(0)
        
        # Behavior settings
        self.preserve_text_cb.setChecked(True)
        self.auto_play_cb.setChecked(False)
        self.show_progress_cb.setChecked(True)
        
        # Advanced settings
        self.max_concurrent_spin.setValue(3)
        self.timeout_spin.setValue(30)