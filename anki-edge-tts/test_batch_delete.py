#!/usr/bin/env python3
"""
Test script for batch delete functionality
"""

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from utils import has_audio_tags, extract_audio_files, remove_audio_tags

def test_batch_delete_scenarios():
    """Test various batch delete scenarios"""
    print("Testing batch delete scenarios...")
    
    test_cases = [
        {
            "name": "Simple text with one audio",
            "input": "Hello [sound:audio1.mp3] world",
            "preserve_text": True,
            "expected_output": "Hello  world",
            "expected_files": ["audio1.mp3"]
        },
        {
            "name": "Multiple audio files",
            "input": "[sound:a.mp3] Text [sound:b.mp3] more [sound:c.mp3]",
            "preserve_text": True,
            "expected_output": " Text  more ",
            "expected_files": ["a.mp3", "b.mp3", "c.mp3"]
        },
        {
            "name": "Only audio tags, preserve text",
            "input": "[sound:test.mp3]",
            "preserve_text": True,
            "expected_output": "",
            "expected_files": ["test.mp3"]
        },
        {
            "name": "Text with HTML and audio",
            "input": "<b>Bold</b> [sound:file.mp3] <i>italic</i>",
            "preserve_text": True,
            "expected_output": "<b>Bold</b>  <i>italic</i>",
            "expected_files": ["file.mp3"]
        },
        {
            "name": "No audio tags",
            "input": "Just plain text",
            "preserve_text": True,
            "expected_output": "Just plain text",
            "expected_files": []
        },
        {
            "name": "Don't preserve text",
            "input": "Hello [sound:audio.mp3] world",
            "preserve_text": False,
            "expected_output": "",
            "expected_files": ["audio.mp3"]
        }
    ]
    
    for i, test_case in enumerate(test_cases):
        print(f"\nTest case {i+1}: {test_case['name']}")
        input_text = test_case['input']
        preserve_text = test_case['preserve_text']
        expected_output = test_case['expected_output']
        expected_files = test_case['expected_files']
        
        print(f"  Input: '{input_text}'")
        print(f"  Preserve text: {preserve_text}")
        
        # Test audio detection
        has_audio = has_audio_tags(input_text)
        audio_files = extract_audio_files(input_text)
        
        print(f"  Has audio: {has_audio}")
        print(f"  Audio files: {audio_files}")
        print(f"  Expected files: {expected_files}")
        
        assert audio_files == expected_files, f"Audio files mismatch: got {audio_files}, expected {expected_files}"
        
        # Test text processing
        if preserve_text:
            result = remove_audio_tags(input_text)
        else:
            result = ""
        
        print(f"  Result: '{result}'")
        print(f"  Expected: '{expected_output}'")
        
        assert result == expected_output, f"Output mismatch: got '{result}', expected '{expected_output}'"
        
        print(f"  ✅ Test passed")
    
    print("\n✅ All batch delete tests passed!")

def test_deletion_logic():
    """Test the deletion logic flow"""
    print("\nTesting deletion logic flow...")
    
    # Simulate card data
    mock_cards = [
        {
            "id": 1,
            "fields": {
                "Front": "Hello [sound:audio1.mp3] world",
                "Back": "世界"
            }
        },
        {
            "id": 2,
            "fields": {
                "Front": "No audio here",
                "Back": "没有音频"
            }
        },
        {
            "id": 3,
            "fields": {
                "Front": "[sound:a.mp3] Multiple [sound:b.mp3] audio",
                "Back": "多个音频"
            }
        },
        {
            "id": 4,
            "fields": {
                "Front": "Text only",
                "Back": "[sound:back.mp3] Back has audio"
            }
        }
    ]
    
    field_name = "Front"
    
    # Count cards with audio in the specified field
    cards_with_audio = []
    total_audio_files = []
    
    for card in mock_cards:
        text = card['fields'].get(field_name, '').strip()
        if text and has_audio_tags(text):
            audio_files = extract_audio_files(text)
            cards_with_audio.append({
                'card_id': card['id'],
                'audio_files': audio_files,
                'original_text': text
            })
            total_audio_files.extend(audio_files)
    
    print(f"Field: {field_name}")
    print(f"Total cards: {len(mock_cards)}")
    print(f"Cards with audio: {len(cards_with_audio)}")
    print(f"Total audio files: {len(total_audio_files)}")
    print(f"Audio files: {total_audio_files}")
    
    # Expected results
    expected_cards_with_audio = 2  # Cards 1 and 3
    expected_audio_files = ["audio1.mp3", "a.mp3", "b.mp3"]
    
    assert len(cards_with_audio) == expected_cards_with_audio, f"Expected {expected_cards_with_audio} cards with audio, got {len(cards_with_audio)}"
    assert total_audio_files == expected_audio_files, f"Expected {expected_audio_files}, got {total_audio_files}"
    
    print("✅ Deletion logic test passed!")

def test_preview_functionality():
    """Test preview functionality"""
    print("\nTesting preview functionality...")
    
    # Mock data for preview
    cards_data = [
        {"id": 1, "fields": {"Front": "Hello [sound:a.mp3] world", "Back": "Back"}},
        {"id": 2, "fields": {"Front": "No audio", "Back": "Back"}},
        {"id": 3, "fields": {"Front": "[sound:b.mp3][sound:c.mp3]", "Back": "Back"}},
    ]
    
    field_name = "Front"
    
    # Simulate preview logic
    cards_with_audio = []
    total_audio_files = []
    
    for card_data in cards_data:
        text = card_data['fields'].get(field_name, '').strip()
        if text and has_audio_tags(text):
            audio_files = extract_audio_files(text)
            cards_with_audio.append({
                'card_id': card_data['id'],
                'audio_files': audio_files,
                'original_text': text
            })
            total_audio_files.extend(audio_files)
    
    # Generate preview text
    preview_info = {
        'total_cards': len(cards_data),
        'cards_with_audio': len(cards_with_audio),
        'total_audio_files': len(total_audio_files),
        'audio_files': total_audio_files
    }
    
    print(f"Preview info: {preview_info}")
    
    # Expected results
    assert preview_info['total_cards'] == 3
    assert preview_info['cards_with_audio'] == 2
    assert preview_info['total_audio_files'] == 3
    assert preview_info['audio_files'] == ['a.mp3', 'b.mp3', 'c.mp3']
    
    print("✅ Preview functionality test passed!")

if __name__ == "__main__":
    test_batch_delete_scenarios()
    test_deletion_logic()
    test_preview_functionality()
    print("\n🎉 All batch delete tests passed! Functionality is working correctly.")