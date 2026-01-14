import os
import requests
import time
from gtts import gTTS

# --- LOAD SECRETS ---
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 
TEMPLATE_NAME = "daily_vocabulary"

# --- SMART AI FETCHING ---
def get_content():
    # List of all possible models to try (Priority order)
    # If one fails, it jumps to the next automatically.
    models_to_try = [
        "gemini-2.0-flash",       # Newest
        "gemini-1.5-flash",       # Standard
        "gemini-1.5-pro",         # High quality
        "gemini-1.5-flash-8b",    # Lightweight
        "gemini-pro",             # Classic Stable
        "gemini-1.0-pro"          # Older Stable
    ]
    
    headers = {"Content-Type": "application/json"}
    payload_text = {
        "contents": [{
            "parts": [{"text": "Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence. No bold text."}]
        }]
    }

    # Loop through models until one works
    for model_name in models_to_try:
        print(f"🔄 Trying model: {model_name}...")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GEMINI_KEY}"
        
        response = requests.post(url, headers=headers, json=payload_text)
        
        # SUCCESS!
        if response.status_code == 200:
            print(f"✅ Success with {model_name}!")
            try:
                clean_text = response.json()['candidates'][0]['content']['parts'][0]['text']
                # Get Audio Script using the SAME model that worked
                payload_audio = {
                    "contents": [{
                        "parts": [{"text": f"Read this list slowly for a student: {clean_text}"}]
                    }]
                }
                response_audio = requests.post(url, headers=headers, json=payload_audio)
                audio_script = response_audio.json()['candidates'][0]['content']['parts'][0]['text']
                return clean_text, audio_script
            except:
                print("❌ Parsed empty response, trying next...")
                continue
        
        # FAILURES
        elif response.status_code == 429:
            print(f"⚠️ {model_name} Quota Exceeded (429). Switching...")
        elif response.status_code == 404:
            print(f"⚠️ {model_name} Not Found (404). Switching...")
        else:
            print(f"⚠️ Error {response.status_code}. Switching...")
            
    return "Error", "Error"

# --- AUDIO & WHATSAPP ---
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
    response = requests.post(url, headers=headers, files=files)
    print("Upload Status:", response.json())
    return response.json().get('id')

def send_whatsapp(media_id, message_text):
    if not media_id: return
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    data = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "template",
        "template": {
            "name": TEMPLATE_NAME,
            "language": {"code": "en_US"},
            "components": [
                {"type": "header", "parameters": [{"type": "audio", "audio": {"id": media_id}}]},
                {"type": "body", "parameters": [{"type": "text", "text": message_text[:1000]}]}
            ]
        }
    }
    requests.post(url, headers=headers, json=data)

# --- EXECUTION ---
if __name__ == "__main__":
    text_data, audio_data = get_content()
    
    if text_data != "Error":
        print("Creating Audio...")
        audio_file = create_audio(audio_data)
        print("Uploading...")
        media_id = upload_media(audio_file)
        print("Sending...")
        send_whatsapp(media_id, text_data)
        print("Done!")
    else:
        print("🚨 ALL MODELS FAILED. Your API Key is completely empty. Please create a key in a NEW Project.")
        exit(1) # Force fail so we see the red cross
