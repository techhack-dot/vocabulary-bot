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
# Using Groq API Key
GROQ_API_KEY = os.environ["GROQ_API_KEY"] 

# Your working template name
TEMPLATE_NAME = "vocab_list_5" 
TEMPLATE_LANG = "en_US"

def get_content():
    # Groq API endpoint
    api_url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    # Retry logic
    for attempt in range(1, 4):
        print(f"🤖 Asking Groq (Attempt {attempt}/3)...")
        
        topic = random.choice(["business", "nature", "emotions", "technology", "art", "history"])
        prompt = f"Teach me 5 useful English words related to {topic}. Format exactly: Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning."
        
        payload = {
            "messages": [{"role": "user", "content": prompt}],
            "model": "llama3-8b-8192" # Using the fast Llama 3 8b model
        }
        
        try:
            response = requests.post(api_url, headers=headers, json=payload, timeout=20)
            
            if response.status_code == 200:
                result = response.json()
                full_text = result['choices'][0]['message']['content']
                parts = full_text.split("|||")
                clean_parts = [p.strip() for p in parts if p.strip()]
                
                if len(clean_parts) >= 5:
                    print("✅ Groq AI Success!")
                    return clean_parts[:5]
                else:
                    print(f"⚠️ AI returned incomplete list: {len(clean_parts)} items.")
            else:
                print(f"⚠️ AI Server Error: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"⚠️ Connection Error: {e}")
        
        time.sleep(3)

    print("🚨 CRITICAL FAILURE: AI could not generate words after 3 attempts.")
    sys.exit(1)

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
