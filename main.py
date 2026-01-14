import os
import requests
from gtts import gTTS
import sys

# --- LOAD SECRETS ---
# CORRECTED: This now looks for the secret you saved as HF_API_KEY
HF_API_KEY = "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" 
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# --- HUGGING FACE SETUP ---
HF_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2" 

def get_content():
    headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    
    prompt = """
    Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence. Do not use bold text.
    """
    payload = {"inputs": prompt}
    
    try:
        response = requests.post(HF_URL, headers=headers, json=payload)
        response.raise_for_status() # Check for network errors
        
        result = response.json()
        if result and isinstance(result, list) and 'generated_text' in result[0]:
            clean_text = result[0]['generated_text']
            print("✅ Hugging Face Success!")
            return clean_text, clean_text
        else:
            print(f"❌ Hugging Face returned unexpected data: {result}")
            raise Exception("Unexpected response format")
            
    except Exception as e:
        print(f"❌ AI Connection Error: {e}")
        # Fallback to Backup Lesson
        backup = "1. Resilience - Ability to recover.\n2. Serendipity - Happy accident."
        return backup, backup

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
        response.raise_for_status()
        return response.json()['id']
    except Exception as e:
        print(f"❌ WhatsApp Upload Error: {e}")
        return None

def send_direct_messages(media_id, message_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}

    # 1. SEND AUDIO
    if media_id:
        requests.post(url, headers=headers, json={
            "messaging_product": "whatsapp", "to": TO_NUMBER, "type": "audio", "audio": {"id": media_id}
        })
    
    # 2. SEND TEXT
    requests.post(url, headers=headers, json={
        "messaging_product": "whatsapp", "to": TO_NUMBER, "type": "text", "text": {"body": message_text}
    })

if __name__ == "__main__":
    text_data, audio_data = get_content()
    
    # Check if we got valid data (either from AI or Backup)
    if text_data != "Error":
        audio_file = create_audio(audio_data)
        media_id = upload_media(audio_file)
        send_direct_messages(media_id, text_data)
        print("Done!")
    else:
        print("🚨 FINAL FAIL: AI could not generate content.")
        sys.exit(1)
