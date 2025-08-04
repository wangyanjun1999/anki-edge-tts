"""
Anki Edge TTS Plugin Main Module
Provides batch TTS generation using Microsoft Edge TTS
"""

import os
import sys
import json
from typing import List, Dict, Optional, Tuple
from pathlib import Path

# Add plugin directory to path for dependencies
plugin_dir = Path(__file__).parent
deps_path = str(plugin_dir / "deps")
if deps_path not in sys.path:
    sys.path.insert(0, deps_path)

from aqt import mw, gui_hooks
from aqt.qt import *
from aqt.utils import showInfo, showWarning, askUser, tooltip
from anki.cards import Card
from anki.notes import Note

def init_plugin():
    """Initialize the plugin"""
    try:
        # Install dependencies if needed
        from .utils import install_dependencies
        install_dependencies()
        
        # Add menu items
        setup_menu()
        
        # Setup hooks
        setup_hooks()
        
        # Show initialization message
        tooltip("Edge TTS 插件已加载", period=2000)
        
    except Exception as e:
        showWarning(f"Edge TTS 插件初始化失败: {str(e)}")

def setup_menu():
    """Setup plugin menu items"""
    if not mw or not mw.form:
        return
        
    try:
        # Add to Tools menu in main window
        tools_menu = mw.form.menuTools
        if tools_menu:
            edge_tts_menu = tools_menu.addMenu("Edge TTS")
            
            batch_action = QAction("批量生成语音", mw)
            batch_action.triggered.connect(show_batch_dialog)
            edge_tts_menu.addAction(batch_action)
            
            edge_tts_menu.addSeparator()
            
            delete_action = QAction("批量删除音频", mw)
            delete_action.triggered.connect(show_batch_delete_dialog)
            edge_tts_menu.addAction(delete_action)
            
            edge_tts_menu.addSeparator()
            
            config_action = QAction("设置", mw)
            config_action.triggered.connect(show_config_dialog)
            edge_tts_menu.addAction(config_action)
    except Exception as e:
        print(f"Error setting up main menu: {e}")

def setup_hooks():
    """Setup plugin hooks"""
    gui_hooks.browser_menus_did_init.append(add_browser_menu)

def add_browser_menu(browser):
    """Add menu to browser"""
    if not browser or not browser.form:
        return
        
    try:
        # Add to browser's menubar
        menubar = browser.form.menubar
        if menubar:
            menu = menubar.addMenu("Edge TTS")
            
            batch_action = QAction("批量生成语音", browser)
            batch_action.triggered.connect(lambda: show_batch_dialog_for_browser(browser))
            menu.addAction(batch_action)
            
            menu.addSeparator()
            
            delete_action = QAction("批量删除音频", browser)
            delete_action.triggered.connect(lambda: show_batch_delete_dialog_for_browser(browser))
            menu.addAction(delete_action)
            
            menu.addSeparator()
            
            config_action = QAction("设置", browser)
            config_action.triggered.connect(show_config_dialog)
            menu.addAction(config_action)
    except Exception as e:
        print(f"Error setting up browser menu: {e}")

def show_batch_dialog():
    """Show batch TTS dialog"""
    if not mw.col:
        showWarning("请先打开一个牌组")
        return
    
    from .batch_dialog import BatchTTSDialog
    dialog = BatchTTSDialog(mw)
    dialog.exec()

def show_batch_dialog_for_browser(browser):
    """Show batch TTS dialog for browser selection"""
    selected_cards = browser.selectedCards()
    if not selected_cards:
        showWarning("请先选择要生成语音的卡片")
        return
    
    from .batch_dialog import BatchTTSDialog
    dialog = BatchTTSDialog(mw, selected_cards)
    dialog.exec()

def show_batch_delete_dialog():
    """Show batch audio delete dialog"""
    if not mw.col:
        showWarning("请先打开一个牌组")
        return
    
    from .batch_delete_dialog import BatchDeleteDialog
    dialog = BatchDeleteDialog(mw)
    dialog.exec()

def show_batch_delete_dialog_for_browser(browser):
    """Show batch audio delete dialog for browser selection"""
    selected_cards = browser.selectedCards()
    if not selected_cards:
        showWarning("请先选择要删除音频的卡片")
        return
    
    from .batch_delete_dialog import BatchDeleteDialog
    dialog = BatchDeleteDialog(mw, selected_cards)
    dialog.exec()

def show_config_dialog():
    """Show configuration dialog"""
    from .config_dialog import ConfigDialog
    dialog = ConfigDialog(mw)
    dialog.exec()