import os
import requests
from gtts import gTTS

# --- LOAD SECRETS ---
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 
TEMPLATE_NAME = "daily_vocab"

# 1. ASK GOOGLE (Direct API Call - No Library Needed)
def get_content():
    # We use the official V1 URL which is stable
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_KEY}"
    
    headers = {"Content-Type": "application/json"}
    
    # Prompt for written text
    payload_text = {
        "contents": [{
            "parts": [{"text": "Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence. No bold text."}]
        }]
    }
    
    response = requests.post(url, headers=headers, json=payload_text)
    # If this fails, print why
    if response.status_code != 200:
        print("Google Error:", response.text)
        return "Error getting words", "Error"
        
    clean_text = response.json()['candidates'][0]['content']['parts'][0]['text']

    # Prompt for audio script
    payload_audio = {
        "contents": [{
            "parts": [{"text": f"Read this list slowly for a student: {clean_text}"}]
        }]
    }
    response_audio = requests.post(url, headers=headers, json=payload_audio)
    audio_script = response_audio.json()['candidates'][0]['content']['parts'][0]['text']
    
    return clean_text, audio_script

# 2. CREATE AUDIO
def create_audio(script):
    tts = gTTS(text=script, lang='en', slow=False) 
    filename = "lesson.mp3"
    tts.save(filename)
    return filename

# 3. UPLOAD TO WHATSAPP
def upload_media(filename):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/media"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}
    files = {
        'file': (filename, open(filename, 'rb'), 'audio/mpeg'),
        'type': (None, 'audio/mpeg'),
        'messaging_product': (None, 'whatsapp')
    }
    response = requests.post(url, headers=headers, files=files)
    print("Upload Status:", response.json())
    return response.json()['id']

# 4. SEND MESSAGE
def send_whatsapp(media_id, message_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    data = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "template",
        "template": {
            "name": TEMPLATE_NAME,
            "language": {"code": "en_US"},
            "components": [
                {
                    "type": "header",
                    "parameters": [{"type": "audio", "audio": {"id": media_id}}]
                },
                {
                    "type": "body",
                    "parameters": [{"type": "text", "text": message_text[:1000]}]
                }
            ]
        }
    }
    response = requests.post(url, headers=headers, json=data)
    print("Send Status:", response.json())

# EXECUTE
if __name__ == "__main__":
    print("1. Asking Google...")
    text_data, audio_data = get_content()
    
    if text_data != "Error getting words":
        print("2. Making Audio...")
        audio_file = create_audio(audio_data)
        
        print("3. Uploading...")
        media_id = upload_media(audio_file)
        
        print("4. Sending...")
        send_whatsapp(media_id, text_data)
        print("Done!")
    else:
        print("Failed to get words from Google.")
