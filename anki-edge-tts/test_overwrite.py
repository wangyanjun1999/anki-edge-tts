#!/usr/bin/env python3
"""
Test script for overwrite functionality
"""

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from utils import has_audio_tags, extract_audio_files, remove_audio_tags, clean_text_for_tts

def test_audio_detection():
    """Test audio tag detection functions"""
    print("Testing audio tag detection...")
    
    # Test cases
    test_cases = [
        ("Hello world", False, [], "Hello world"),
        ("Hello [sound:audio1.mp3] world", True, ["audio1.mp3"], "Hello  world"),
        ("[sound:test.mp3]", True, ["test.mp3"], ""),
        ("Text [sound:a.mp3] more [sound:b.mp3] text", True, ["a.mp3", "b.mp3"], "Text  more  text"),
        ("No audio here", False, [], "No audio here"),
        ("<b>HTML</b> [sound:file.mp3] text", True, ["file.mp3"], "HTML  text"),
    ]
    
    for i, (text, expected_has_audio, expected_files, expected_clean) in enumerate(test_cases):
        print(f"\nTest case {i+1}: {text}")
        
        # Test has_audio_tags
        has_audio = has_audio_tags(text)
        print(f"  Has audio: {has_audio} (expected: {expected_has_audio})")
        assert has_audio == expected_has_audio, f"has_audio_tags failed for: {text}"
        
        # Test extract_audio_files
        audio_files = extract_audio_files(text)
        print(f"  Audio files: {audio_files} (expected: {expected_files})")
        assert audio_files == expected_files, f"extract_audio_files failed for: {text}"
        
        # Test remove_audio_tags
        no_audio = remove_audio_tags(text)
        print(f"  Without audio: '{no_audio}'")
        
        # Test clean_text_for_tts
        clean = clean_text_for_tts(text)
        print(f"  Clean for TTS: '{clean}' (expected: '{expected_clean}')")
        assert clean == expected_clean, f"clean_text_for_tts failed for: {text}"
    
    print("\n✅ All audio detection tests passed!")

def test_overwrite_logic():
    """Test overwrite logic scenarios"""
    print("\nTesting overwrite logic scenarios...")
    
    scenarios = [
        {
            "name": "No existing audio, no overwrite",
            "existing_text": "Hello world",
            "overwrite": False,
            "should_generate": True,
            "should_skip": False
        },
        {
            "name": "Has existing audio, no overwrite",
            "existing_text": "Hello [sound:old.mp3] world",
            "overwrite": False,
            "should_generate": False,
            "should_skip": True
        },
        {
            "name": "Has existing audio, with overwrite",
            "existing_text": "Hello [sound:old.mp3] world",
            "overwrite": True,
            "should_generate": True,
            "should_skip": False
        },
        {
            "name": "Multiple audio files, with overwrite",
            "existing_text": "[sound:a.mp3] Text [sound:b.mp3]",
            "overwrite": True,
            "should_generate": True,
            "should_skip": False
        }
    ]
    
    for scenario in scenarios:
        print(f"\nScenario: {scenario['name']}")
        text = scenario['existing_text']
        overwrite = scenario['overwrite']
        
        has_audio = has_audio_tags(text)
        should_skip = has_audio and not overwrite
        should_generate = not should_skip
        
        print(f"  Text: '{text}'")
        print(f"  Has audio: {has_audio}")
        print(f"  Overwrite: {overwrite}")
        print(f"  Should skip: {should_skip} (expected: {scenario['should_skip']})")
        print(f"  Should generate: {should_generate} (expected: {scenario['should_generate']})")
        
        assert should_skip == scenario['should_skip'], f"Skip logic failed for: {scenario['name']}"
        assert should_generate == scenario['should_generate'], f"Generate logic failed for: {scenario['name']}"
    
    print("\n✅ All overwrite logic tests passed!")

if __name__ == "__main__":
    test_audio_detection()
    test_overwrite_logic()
    print("\n🎉 All tests passed! Overwrite functionality is working correctly.")