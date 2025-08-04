"""
Utility functions for Edge TTS plugin
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Dict, Any

from aqt.utils import showInfo, showWarning

def get_plugin_dir() -> Path:
    """Get plugin directory path"""
    return Path(__file__).parent

def get_config_path() -> Path:
    """Get configuration file path"""
    return get_plugin_dir() / "config.json"

def get_config() -> Dict[str, Any]:
    """Load plugin configuration"""
    config_path = get_config_path()
    
    default_config = {
        'default_voice': 'en-US-AndrewMultilingualNeural',
        'default_rate': '-20%',
        'audio_quality': '标准',
        'preserve_text': True,
        'overwrite_existing': False,
        'auto_play': False,
        'show_progress': True,
        'max_concurrent': 3,
        'timeout': 30
    }
    
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            # Merge with defaults to ensure all keys exist
            default_config.update(config)
            return default_config
        except Exception as e:
            print(f"Error loading config: {e}")
            return default_config
    
    return default_config

def save_config(config: Dict[str, Any]):
    """Save plugin configuration"""
    config_path = get_config_path()
    
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    except Exception as e:
        showWarning(f"保存配置时出错: {e}")

def install_dependencies():
    """Install required dependencies"""
    plugin_dir = get_plugin_dir()
    deps_dir = plugin_dir / "deps"
    
    # Check if dependencies are already installed
    if (deps_dir / "edge_tts").exists():
        return True
    
    try:
        # Create deps directory
        deps_dir.mkdir(exist_ok=True)
        
        # Install edge-tts using pip
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "--target", str(deps_dir),
            "edge-tts==6.1.9"
        ])
        
        showInfo("依赖安装完成")
        return True
        
    except subprocess.CalledProcessError as e:
        showWarning(f"安装依赖时出错: {e}")
        return False
    except Exception as e:
        showWarning(f"安装依赖时出现未知错误: {e}")
        return False

def check_dependencies() -> bool:
    """Check if all dependencies are available"""
    try:
        plugin_dir = get_plugin_dir()
        deps_dir = plugin_dir / "deps"
        
        # Add deps to path temporarily
        if str(deps_dir) not in sys.path:
            sys.path.insert(0, str(deps_dir))
        
        import edge_tts
        return True
    except ImportError:
        return False

def get_media_dir() -> Path:
    """Get Anki media directory"""
    from aqt import mw
    if mw and mw.col:
        return Path(mw.col.media.dir())
    return Path.home() / "anki_media"

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for cross-platform compatibility"""
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    if len(filename) > 100:
        filename = filename[:100]
    
    return filename.strip()

def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable format"""
    if seconds < 60:
        return f"{seconds:.1f}秒"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}分{secs}秒"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}小时{minutes}分钟"

def get_log_dir() -> Path:
    """Get log directory path"""
    log_dir = get_plugin_dir() / "logs"
    log_dir.mkdir(exist_ok=True)
    return log_dir

def cleanup_temp_files():
    """Clean up temporary audio files"""
    import tempfile
    temp_dir = Path(tempfile.gettempdir()) / "anki_edge_tts"
    
    if temp_dir.exists():
        try:
            import shutil
            shutil.rmtree(temp_dir)
        except Exception as e:
            print(f"Error cleaning up temp files: {e}")

def validate_text_for_tts(text: str) -> tuple[bool, str]:
    """
    Validate text for TTS generation
    Returns (is_valid, error_message)
    """
    if not text or not text.strip():
        return False, "文本为空"
    
    # Remove HTML tags for length check
    import re
    clean_text = re.sub(r'<[^>]+>', '', text)
    
    if len(clean_text.strip()) == 0:
        return False, "文本只包含HTML标签"
    
    if len(clean_text) > 1000:
        return False, "文本过长（超过1000字符）"
    
    return True, ""

def has_audio_tags(text: str) -> bool:
    """Check if text contains audio tags"""
    import re
    return bool(re.search(r'\[sound:[^\]]+\]', text))

def extract_audio_files(text: str) -> list[str]:
    """Extract audio filenames from text"""
    import re
    matches = re.findall(r'\[sound:([^\]]+)\]', text)
    return matches

def remove_audio_tags(text: str) -> str:
    """Remove all audio tags from text"""
    import re
    return re.sub(r'\[sound:[^\]]+\]', '', text).strip()

def clean_text_for_tts(text: str) -> str:
    """Clean text for TTS generation by removing HTML and audio tags"""
    import re
    # Remove audio tags
    text = remove_audio_tags(text)
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    return text.strip()