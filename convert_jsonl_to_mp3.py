import json
import os
from pathlib import Path

# Try to import gTTS first, fall back to pyttsx3
try:
    from gtts import gTTS
    USE_GTTS = True
except ImportError:
    import pyttsx3
    USE_GTTS = False

# Create output folder
output_folder = Path(__file__).parent / "mp3_output"
output_folder.mkdir(exist_ok=True)

def convert_text_to_mp3(text, filename, use_gtts=USE_GTTS):
    """Convert text to MP3 and save with given filename"""
    try:
        if use_gtts:
            # Using gTTS (requires internet connection)
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(str(filename))
        else:
            # Using pyttsx3 (offline)
            engine = pyttsx3.init()
            engine.save_to_file(text, str(filename))
            engine.runAndWait()
        print(f"✓ Created: {filename.name}")
        return True
    except Exception as e:
        print(f"✗ Error creating {filename.name}: {e}")
        return False

def main():
    jsonl_file = Path(__file__).parent / "text_convert_mp3.jsonl"
    
    if not jsonl_file.exists():
        print(f"Error: JSONL file not found at {jsonl_file}")
        return
    
    success_count = 0
    error_count = 0
    
    with open(jsonl_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            try:
                data = json.loads(line.strip())
                entry_id = data.get('id', str(line_num))
                conversations = data.get('conversations', [])
                
                for conv in conversations:
                    sender = conv.get('from')
                    text = conv.get('value', '').strip()
                    
                    if not text:
                        continue
                    
                    # Determine filename based on sender
                    if sender == 'human':
                        filename = output_folder / f"human_{entry_id}.mp3"
                    elif sender == 'gpt':
                        filename = output_folder / f"gpt_{entry_id}.mp3"
                    else:
                        print(f"⚠ Unknown sender type '{sender}' in entry {entry_id}")
                        continue
                    
                    if convert_text_to_mp3(text, filename, USE_GTTS):
                        success_count += 1
                    else:
                        error_count += 1
                        
            except json.JSONDecodeError as e:
                print(f"✗ Error parsing line {line_num}: {e}")
                error_count += 1
            except Exception as e:
                print(f"✗ Error processing line {line_num}: {e}")
                error_count += 1
    
    print("\n" + "="*50)
    print(f"Conversion complete!")
    print(f"✓ Successful: {success_count}")
    print(f"✗ Failed: {error_count}")
    print(f"Output folder: {output_folder.absolute()}")

if __name__ == "__main__":
    main()
