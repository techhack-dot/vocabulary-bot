import os
import requests
from gtts import gTTS
import urllib.parse
import sys
import random
import time

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# Your working 5-slot template name
TEMPLATE_NAME = "vocab_list_5" 
TEMPLATE_LANG = "en_US"

def get_content():
    # Retry logic: Try 3 times
    for attempt in range(1, 4):
        print(f"🤖 Asking TheB.ai (Attempt {attempt}/3)...")
        
        # 1. Randomize the prompt to get new words
        topics = ["business", "nature", "emotions", "technology", "art", "history"]
        topic = random.choice(topics)
        seed = random.randint(1, 99999)
        
        # 2. Construct the prompt
        prompt = f"Teach me 5 useful English words related to {topic}. Format exactly: Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. (Seed {seed})"
        
        # 3. Use TheB.ai's public endpoint
        # The API is simple: just add the prompt to the URL
        url = f"https://theb.ai/api/free-gpt?text={urllib.parse.quote(prompt)}"
        
        try:
            # Fake a browser user-agent to avoid being blocked
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            response = requests.get(url, headers=headers, timeout=20) # Increased timeout for reliability
            
            if response.status_code == 200:
                full_text = response.json().get('message', '')
                parts = full_text.split("|||")
                clean_parts = [p.strip() for p in parts if p.strip()]
                
                if len(clean_parts) >= 5:
                    print("✅ AI Success!")
                    return clean_parts[:5]
                else:
                    print(f"⚠️ AI returned incomplete list: {len(clean_parts)} items.")
            else:
                print(f"⚠️ AI Server Error: {response.status_code}")
                
        except Exception as e:
            print(f"⚠️ Connection Error: {e}")
        
        time.sleep(3) # Wait 3 seconds before trying again

    # If we get here, all 3 attempts failed
    print("🚨 CRITICAL FAILURE: TheB.ai could not generate words after 3 attempts.")
    sys.exit(1) # Crash the script to show a Red Cross ❌

def create_audio(word_list):
    script = f"Here are your daily words. 1. {word_list[0]}. 2. {word_list[1]}. 3. {word_list[2]}. 4. {word_list[3]}. 5. {word_list[4]}."
    tts = gTTS(text=script, lang='en', slow=False) 
    filename = "lesson.mp3"
    tts.save(filename)
    return filename

def upload_media(filename):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/media"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}
    files = {
        'file': (filename, open(filename, 'rb'), 'audio/mpeg'),
        'type': (None, 'audio/mpeg'),
        'messaging_product': (None, 'whatsapp')
    }
    try:
        response = requests.post(url, headers=headers, files=files)
        return response.json().get('id')
    except:
        return None

def send_sequence(media_id, word_list):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    data_template = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "template",
        "template": {
            "name": TEMPLATE_NAME,
            "language": {"code": TEMPLATE_LANG},
            "components": [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": word_list[0][:150]},
                        {"type": "text", "text": word_list[1][:150]},
                        {"type": "text", "text": word_list[2][:150]},
                        {"type": "text", "text": word_list[3][:150]},
                        {"type": "text", "text": word_list[4][:150]}
                    ]
                }
            ]
        }
    }
    requests.post(url, headers=headers, json=data_template)

    if media_id:
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        requests.post(url, headers=headers, json=data_audio)

if __name__ == "__main__":
    words_array = get_content()
    audio_file = create_audio(words_array)
    media_id = upload_media(audio_file)
    send_sequence(media_id, words_array)
    print("Done!")
