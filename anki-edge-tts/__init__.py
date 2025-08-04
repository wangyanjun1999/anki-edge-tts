# Anki Edge TTS Plugin
# Version: 1.0.0
# Compatible with Anki 25.07.5+

try:
    # Try to use the main functionality
    from . import main
    main.init_plugin()
    print("Edge TTS: Main plugin loaded successfully")
    
except Exception as e:
    print(f"Edge TTS Plugin main initialization error: {e}")
    # Fallback to simplified version
    try:
        from . import simple_init
        print("Edge TTS: Fallback to simplified initialization")
    except Exception as e2:
        print(f"Edge TTS Plugin simplified initialization error: {e2}")
        # Final fallback
        try:
            from aqt import mw
            from aqt.qt import QAction
            from aqt.utils import showInfo
            
            if mw and hasattr(mw, 'form') and mw.form:
                action = QAction("Edge TTS (错误)", mw)
                action.triggered.connect(lambda: showInfo(f"插件加载失败:\n主要错误: {e}\n简化版错误: {e2}"))
                mw.form.menuTools.addAction(action)
        except:
            pass