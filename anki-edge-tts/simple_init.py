"""
Simplified initialization for Edge TTS plugin
Focus on getting the menu to show up first
"""

from aqt import mw, gui_hooks
from aqt.qt import QAction, QMenu
from aqt.utils import showInfo, showWarning

def simple_batch_dialog():
    """Simple placeholder for batch dialog"""
    showInfo("Edge TTS 批量生成功能\n\n这是一个占位符，完整功能正在开发中...")

def simple_config_dialog():
    """Simple placeholder for config dialog"""
    showInfo("Edge TTS 设置\n\n设置界面正在开发中...")

def setup_main_menu():
    """Setup menu in main window"""
    if not mw or not hasattr(mw, 'form') or not mw.form:
        return False
        
    try:
        # Get tools menu
        tools_menu = mw.form.menuTools
        if not tools_menu:
            return False
            
        # Create Edge TTS submenu
        edge_tts_menu = QMenu("Edge TTS", mw)
        tools_menu.addMenu(edge_tts_menu)
        
        # Add batch action
        batch_action = QAction("批量生成语音", mw)
        batch_action.triggered.connect(simple_batch_dialog)
        edge_tts_menu.addAction(batch_action)
        
        # Add config action
        config_action = QAction("设置", mw)
        config_action.triggered.connect(simple_config_dialog)
        edge_tts_menu.addAction(config_action)
        
        return True
        
    except Exception as e:
        print(f"Error setting up main menu: {e}")
        return False

def setup_browser_menu(browser):
    """Setup menu in browser window"""
    if not browser or not hasattr(browser, 'form') or not browser.form:
        return
        
    try:
        # Get browser menubar
        menubar = browser.form.menubar
        if not menubar:
            return
            
        # Create Edge TTS menu
        edge_tts_menu = QMenu("Edge TTS", browser)
        menubar.addMenu(edge_tts_menu)
        
        # Add batch action
        batch_action = QAction("批量生成语音", browser)
        batch_action.triggered.connect(lambda: browser_batch_dialog(browser))
        edge_tts_menu.addAction(batch_action)
        
        # Add config action
        config_action = QAction("设置", browser)
        config_action.triggered.connect(simple_config_dialog)
        edge_tts_menu.addAction(config_action)
        
    except Exception as e:
        print(f"Error setting up browser menu: {e}")

def browser_batch_dialog(browser):
    """Browser-specific batch dialog"""
    try:
        selected_cards = browser.selectedCards()
        if not selected_cards:
            showWarning("请先选择要生成语音的卡片")
            return
            
        showInfo(f"已选择 {len(selected_cards)} 张卡片\n\n批量生成功能正在开发中...")
    except Exception as e:
        showWarning(f"获取选中卡片时出错: {e}")

def init_simple_plugin():
    """Initialize the simplified plugin"""
    try:
        # Setup main window menu
        if setup_main_menu():
            print("Edge TTS: Main menu setup successful")
        else:
            print("Edge TTS: Main menu setup failed")
        
        # Setup browser menu hook
        gui_hooks.browser_menus_did_init.append(setup_browser_menu)
        print("Edge TTS: Browser menu hook registered")
        
        # Show success message
        if mw:
            from aqt.utils import tooltip
            tooltip("Edge TTS 插件已加载 (简化版)", period=3000)
            
    except Exception as e:
        print(f"Edge TTS plugin initialization failed: {e}")
        if mw:
            showWarning(f"Edge TTS 插件初始化失败: {e}")

# Initialize immediately
init_simple_plugin()