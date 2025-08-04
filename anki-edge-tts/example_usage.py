#!/usr/bin/env python3
"""
Example usage of the batch delete functionality
This script demonstrates how the batch delete feature works
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from utils import has_audio_tags, extract_audio_files, remove_audio_tags

def example_batch_delete():
    """Example of batch delete functionality"""
    print("=== Anki Edge TTS 批量删除音频示例 ===\n")
    
    # 模拟卡片数据
    sample_cards = [
        {
            "id": 1,
            "fields": {
                "Front": "Hello [sound:hello.mp3] world",
                "Back": "你好世界"
            }
        },
        {
            "id": 2,
            "fields": {
                "Front": "Good morning",
                "Back": "早上好 [sound:morning.mp3]"
            }
        },
        {
            "id": 3,
            "fields": {
                "Front": "[sound:intro.mp3] Introduction [sound:end.mp3]",
                "Back": "介绍"
            }
        },
        {
            "id": 4,
            "fields": {
                "Front": "No audio here",
                "Back": "这里没有音频"
            }
        }
    ]
    
    field_name = "Front"
    
    print(f"处理字段: {field_name}")
    print(f"总卡片数: {len(sample_cards)}\n")
    
    # 分析包含音频的卡片
    cards_with_audio = []
    total_audio_files = []
    
    for card in sample_cards:
        text = card['fields'].get(field_name, '').strip()
        if text and has_audio_tags(text):
            audio_files = extract_audio_files(text)
            cards_with_audio.append({
                'card_id': card['id'],
                'original_text': text,
                'audio_files': audio_files
            })
            total_audio_files.extend(audio_files)
    
    print("=== 分析结果 ===")
    print(f"包含音频的卡片: {len(cards_with_audio)}")
    print(f"总音频文件数: {len(total_audio_files)}")
    print(f"音频文件列表: {total_audio_files}\n")
    
    # 显示详细信息
    print("=== 卡片详情 ===")
    for card_info in cards_with_audio:
        print(f"卡片 {card_info['card_id']}:")
        print(f"  原文: {card_info['original_text']}")
        print(f"  音频文件: {card_info['audio_files']}")
        
        # 演示删除操作
        cleaned_text = remove_audio_tags(card_info['original_text'])
        print(f"  删除音频后: '{cleaned_text}'")
        print()
    
    # 演示不同的删除选项
    print("=== 删除选项演示 ===")
    sample_text = "Hello [sound:audio.mp3] world [sound:end.mp3]"
    print(f"原文: {sample_text}")
    
    # 选项1: 保留文字，删除音频标签
    option1_result = remove_audio_tags(sample_text)
    print(f"保留文字: '{option1_result}'")
    
    # 选项2: 完全清空
    option2_result = ""
    print(f"完全清空: '{option2_result}'")
    
    print("\n=== 操作统计 ===")
    print(f"将要处理的卡片: {len(cards_with_audio)}")
    print(f"将要删除的音频文件: {len(total_audio_files)}")
    print(f"跳过的卡片: {len(sample_cards) - len(cards_with_audio)}")

def example_preview_functionality():
    """Example of preview functionality"""
    print("\n" + "="*50)
    print("=== 预览功能演示 ===\n")
    
    # 模拟预览数据
    cards_data = [
        {"id": 1, "fields": {"Front": "Text [sound:a.mp3] more", "Back": "Back"}},
        {"id": 2, "fields": {"Front": "No audio", "Back": "Back"}},
        {"id": 3, "fields": {"Front": "[sound:b.mp3][sound:c.mp3]", "Back": "Back"}},
        {"id": 4, "fields": {"Front": "Another [sound:d.mp3] text", "Back": "Back"}},
    ]
    
    field_name = "Front"
    
    # 生成预览信息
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
    
    # 显示预览信息
    preview_text = f"预览删除操作:\n\n"
    preview_text += f"• 总卡片数: {len(cards_data)}\n"
    preview_text += f"• 包含音频的卡片: {len(cards_with_audio)}\n"
    preview_text += f"• 将删除的音频文件数: {len(total_audio_files)}\n\n"
    
    if cards_with_audio:
        preview_text += "包含音频的卡片详情:\n"
        for card_info in cards_with_audio:
            preview_text += f"  卡片 {card_info['card_id']}: {len(card_info['audio_files'])} 个音频文件\n"
    else:
        preview_text += "没有找到包含音频的卡片。\n"
    
    print(preview_text)

if __name__ == "__main__":
    example_batch_delete()
    example_preview_functionality()
    
    print("\n" + "="*50)
    print("示例演示完成！")
    print("这展示了批量删除音频功能的核心逻辑。")
    print("在实际使用中，这些操作会在 Anki 的图形界面中进行。")