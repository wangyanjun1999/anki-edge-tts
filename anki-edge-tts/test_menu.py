"""
Simple test to verify menu creation
"""

from aqt import mw, gui_hooks
from aqt.qt import QAction
from aqt.utils import showInfo

def test_menu():
    """Test menu creation"""
    showInfo("Edge TTS 测试菜单被点击了！")

def add_test_menu():
    """Add test menu to main window"""
    if not mw or not mw.form:
        return
        
    # Add to Tools menu
    tools_menu = mw.form.menuTools
    if tools_menu:
        action = QAction("Edge TTS 测试", mw)
        action.triggered.connect(test_menu)
        tools_menu.addAction(action)

def add_browser_test_menu(browser):
    """Add test menu to browser"""
    if not browser or not browser.form:
        return
        
    # Add to browser menubar
    menubar = browser.form.menubar
    if menubar:
        action = QAction("Edge TTS 浏览器测试", browser)
        action.triggered.connect(test_menu)
        menubar.addAction(action)

# Initialize test menus
if mw:
    add_test_menu()

# Hook for browser menu
gui_hooks.browser_menus_did_init.append(add_browser_test_menu)