import os
import requests
from gtts import gTTS
import urllib.parse
import sys

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# YOUR TEMPLATE NAME
TEMPLATE_NAME = "morning_vocab_final" 
TEMPLATE_LANG = "en_US"

def get_content():
    print("🤖 Asking Pollinations AI...")
    # I changed the prompt slightly to make it shorter and easier for the template
    prompt = "Teach me 3 useful English words. Format as: Word: Meaning. Sentence."
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.text, response.text
    except:
        pass
    return "Resilience: Ability to recover. Serendipity: Happy accident.", "Backup"

def create_audio(script):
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

def send_daily_routine(media_id, message_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # 1. CLEAN THE TEXT (Remove NewLines for Template)
    # Templates hate "\n" (Enter key). We replace it with "  " (Double space)
    safe_text = message_text.replace("\n", "  ").replace("\r", " ")

    print("📤 Sending Template...")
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
                    "parameters": [{"type": "text", "text": safe_text[:1000]}]
                }
            ]
        }
    }
    r1 = requests.post(url, headers=headers, json=data_template)
    print(f"Template Response: {r1.json()}")
    
    # If Template fails (because of formatting), try sending Direct Text as backup
    if "error" in r1.json():
        print("⚠️ Template failed. Trying Direct Message...")
        data_direct = {
            "messaging_product": "whatsapp", "to": TO_NUMBER, "type": "text", "text": {"body": message_text}
        }
        requests.post(url, headers=headers, json=data_direct)

    # 2. SEND THE AUDIO
    if media_id:
        print("📤 Sending Audio...")
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        r2 = requests.post(url, headers=headers, json=data_audio)
        print(f"Audio Response: {r2.json()}")

if __name__ == "__main__":
    text_data, audio_data = get_content()
    audio_file = create_audio(audio_data)
    media_id = upload_media(audio_file)
    send_daily_routine(media_id, text_data)
    print("Done!")
