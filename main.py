import os
import requests
from gtts import gTTS
import urllib.parse
import sys

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# USE THE TEMPLATE THAT WORKED BEFORE (The simple one)
# If you deleted "morning_vocab_final", use any other active template name you have.
TEMPLATE_NAME = "morning_vocab_final" 
TEMPLATE_LANG = "en_US"

def get_content():
    print("🤖 Asking Pollinations AI...")
    # Ask for 5 words
    prompt = "Teach me 5 useful English words. Format as: Word: Meaning."
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.text, response.text
    except:
        pass
    return "1. Resilience: Recover quickly.\n2. Serendipity: Happy accident.", "Backup"

def create_audio(script):
    # Make the audio speak slowly and clearly
    clean_script = script.replace("*", "").replace("\n", ". ")
    tts = gTTS(text=f"Here are your 5 words. {clean_script}", lang='en', slow=False) 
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

def send_daily_routine(media_id, full_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # 1. SEND TEMPLATE (Door Opener)
    # This just pings your phone to wake it up.
    # It must be a template that requires NO parameters or just 1 text parameter.
    print("1. Sending Door Opener...")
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
                    "parameters": [{"type": "text", "text": "Click for today's words!"}]
                }
            ]
        }
    }
    r1 = requests.post(url, headers=headers, json=data_template)
    print(f"Template Status: {r1.json()}")

    # 2. SEND AUDIO (Direct)
    if media_id:
        print("2. Sending Audio...")
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        requests.post(url, headers=headers, json=data_audio)

    # 3. SEND CLEAN LIST (Direct Text)
    # Direct messages allow nicely formatted lists!
    print("3. Sending Clean List...")
    
    # Add a bold header and emojis
    formatted_msg = f"📚 *Daily Vocabulary* 📚\n\n{full_text}\n\nHappy Learning! 🚀"
    
    data_text = {
        "messaging_product": "whatsapp", 
        "to": TO_NUMBER, 
        "type": "text", 
        "text": {"body": formatted_msg}
    }
    r3 = requests.post(url, headers=headers, json=data_text)
    print(f"List Status: {r3.json()}")

if __name__ == "__main__":
    text_data, audio_data = get_content()
    audio_file = create_audio(audio_data)
    media_id = upload_media(audio_file)
    send_daily_routine(media_id, text_data)
    print("Done!")
