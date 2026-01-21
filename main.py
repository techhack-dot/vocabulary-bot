import os
import requests
from gtts import gTTS
import urllib.parse
import time

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# *** MUST MATCH YOUR NEW TEXT-ONLY TEMPLATE ***
TEMPLATE_NAME = "vocab_list_5" 
TEMPLATE_LANG = "en_US"

def get_content():
    print("🤖 Asking Pollinations AI...")
    # Get 5 words separated by |||
    prompt = "Teach me 5 useful English words. Format exactly: Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning."
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            full_text = response.text
            parts = full_text.split("|||")
            clean_parts = [p.strip() for p in parts if p.strip()]
            while len(clean_parts) < 5:
                clean_parts.append("Bonus: Review your list!")
            return clean_parts[:5]
    except:
        pass
    
    return ["Resilience - Recover quickly.", "Serendipity - Happy accident.", "Ephemeral - Short-lived.", "Eloquent - Speaks well.", "Solitude - Being alone."]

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

def send_final_sequence(media_id, word_list):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # 1. SEND THE TEXT LIST (Template)
    print("📤 Sending Text Template...")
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
                        {"type": "text", "text": word_list[0][:100]},
                        {"type": "text", "text": word_list[1][:100]},
                        {"type": "text", "text": word_list[2][:100]},
                        {"type": "text", "text": word_list[3][:100]},
                        {"type": "text", "text": word_list[4][:100]}
                    ]
                }
            ]
        }
    }
    r1 = requests.post(url, headers=headers, json=data_template)
    print(f"Template Status: {r1.json()}")

    # 2. SEND THE AUDIO (Direct Message)
    if media_id:
        print("⏳ Waiting 2 seconds...")
        time.sleep(2) # Wait for text to arrive first
        print("📤 Sending Separate Audio...")
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        r2 = requests.post(url, headers=headers, json=data_audio)
        print(f"Audio Status: {r2.json()}")

if __name__ == "__main__":
    words_array = get_content()
    audio_file = create_audio(words_array)
    media_id = upload_media(audio_file)
    send_final_sequence(media_id, words_array)
    print("Done!")
