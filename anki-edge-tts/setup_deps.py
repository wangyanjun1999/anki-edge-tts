"""
Dependency setup script for Edge TTS plugin
This script will be run automatically when the plugin loads
"""

import os
import sys
import subprocess
from pathlib import Path

def setup_dependencies():
    """Setup plugin dependencies"""
    plugin_dir = Path(__file__).parent
    deps_dir = plugin_dir / "deps"
    
    print("Setting up Edge TTS plugin dependencies...")
    
    # Create deps directory
    deps_dir.mkdir(exist_ok=True)
    
    # Add to Python path
    if str(deps_dir) not in sys.path:
        sys.path.insert(0, str(deps_dir))
    
    # Check if edge-tts is already available
    try:
        import edge_tts
        print("edge-tts is already available")
        return True
    except ImportError:
        pass
    
    # Install edge-tts
    try:
        print("Installing edge-tts...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "--target", str(deps_dir),
            "--no-deps",  # Don't install dependencies to avoid conflicts
            "edge-tts>=6.1.9"
        ])
        
        # Install required dependencies manually
        dependencies = [
            "aiohttp>=3.8.0",
            "certifi",
            "charset-normalizer",
            "idna",
            "multidict",
            "yarl",
            "aiosignal",
            "frozenlist",
            "attrs"
        ]
        
        for dep in dependencies:
            try:
                subprocess.check_call([
                    sys.executable, "-m", "pip", "install", 
                    "--target", str(deps_dir),
                    "--no-deps",
                    dep
                ])
            except subprocess.CalledProcessError:
                print(f"Warning: Could not install {dep}")
        
        print("Dependencies installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False

if __name__ == "__main__":
    setup_dependencies()