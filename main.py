import os
import requests
from gtts import gTTS
import urllib.parse
import sys

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# *** MUST MATCH YOUR NEW 5-SLOT TEMPLATE NAME ***
TEMPLATE_NAME = "vocab_list_5" 
TEMPLATE_LANG = "en_US"

def get_content():
    print("🤖 Asking Pollinations AI...")
    # Ask for 5 words separated by |||
    prompt = "Teach me 5 useful English words. Format exactly like this: Word: Meaning. Sentence ||| Word: Meaning. Sentence ||| Word: Meaning. Sentence ||| Word: Meaning. Sentence ||| Word: Meaning. Sentence"
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            full_text = response.text
            parts = full_text.split("|||")
            
            # Ensure we have 5 parts. If AI gives less, we pad it with backups.
            clean_parts = [p.strip() for p in parts if p.strip()]
            while len(clean_parts) < 5:
                clean_parts.append("Bonus Word: Study harder!")
                
            return clean_parts[:5] # Return exactly 5 items
            
    except:
        pass
        
    return [
        "Resilience: Ability to recover.", 
        "Serendipity: Happy accident.", 
        "Ephemeral: Short-lived.",
        "Eloquent: Speaks well.",
        "Solitude: Being alone."
    ]

def create_audio(word_list):
    # Speak all 5 words
    script = f"Here is your daily lesson. 1. {word_list[0]}. 2. {word_list[1]}. 3. {word_list[2]}. 4. {word_list[3]}. 5. {word_list[4]}."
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

def send_formatted_template(media_id, word_list):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    print("📤 Sending 5-Word Template...")
    data_template = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "template",
        "template": {
            "name": TEMPLATE_NAME,
            "language": {"code": TEMPLATE_LANG},
            "components": [
                {
                    "type": "header", 
                    "parameters": [{"type": "audio", "audio": {"id": media_id}}]
                },
                {
                    "type": "body",
                    "parameters": [
                        # Fill all 5 holes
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
    print(f"Response: {r.json()}")

if __name__ == "__main__":
    words_array = get_content()
    audio_file = create_audio(words_array)
    media_id = upload_media(audio_file)
    send_formatted_template(media_id, words_array)
    print("Done!")
