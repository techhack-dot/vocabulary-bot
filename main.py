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

# *** USING YOUR 5-SLOT TEMPLATE ***
TEMPLATE_NAME = "vocab_list_5" 
TEMPLATE_LANG = "en_US"

def get_content():
    # Retry logic: Try 3 times to get fresh words
    for attempt in range(1, 4):
        print(f"🤖 Asking Pollinations AI (Attempt {attempt}/3)...")
        
        # 1. Randomize Topic & Seed to force new words
        topics = ["business", "nature", "emotions", "technology", "art", "history"]
        topic = random.choice(topics)
        seed = random.randint(1, 99999)
        
        # 2. Construct Prompt
        prompt = f"Teach me 5 useful English words related to {topic}. Format exactly: Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. (Seed {seed})"
        encoded_prompt = urllib.parse.quote(prompt)
        url = f"https://text.pollinations.ai/{encoded_prompt}"
        
        # 3. Add Fake Browser Headers (Helps avoid blocks)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=15)
            if response.status_code == 200:
                full_text = response.text
                parts = full_text.split("|||")
                # Clean up whitespace
                clean_parts = [p.strip() for p in parts if p.strip()]
                
                # Validation: Did we actually get 5 parts?
                if len(clean_parts) >= 5:
                    print("✅ AI Success!")
                    return clean_parts[:5]
                else:
                    print(f"⚠️ AI returned incomplete list: {len(clean_parts)} items.")
            else:
                print(f"⚠️ AI Server Error: {response.status_code}")
                
        except Exception as e:
            print(f"⚠️ Connection Error: {e}")
        
        # Wait 2 seconds before trying again
        time.sleep(2)

    # IF WE REACH HERE, ALL 3 ATTEMPTS FAILED
    print("🚨 CRITICAL FAILURE: AI could not generate 5 words after 3 attempts.")
    sys.exit(1) # This forces the workflow to show a RED CROSS ❌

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
        if response.status_code != 200:
            print(f"❌ Upload Failed: {response.text}")
            return None
        return response.json().get('id')
    except Exception as e:
        print(f"❌ Upload Error: {e}")
        return None

def send_sequence(media_id, word_list):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    print("📤 Sending 5-Slot Template...")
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
    r = requests.post(url, headers=headers, json=data_template)
    print(f"Template Status: {r.json()}")

    if media_id:
        print("⏳ Waiting 2 seconds...")
        time.sleep(2)
        print("📤 Sending Audio...")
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
