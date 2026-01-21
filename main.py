import os
import requests
from gtts import gTTS
import urllib.parse
import sys

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# *** MUST MATCH YOUR NEW TEMPLATE NAME ***
TEMPLATE_NAME = "vocab_5_audio" 
TEMPLATE_LANG = "en_US"

def get_content():
    print("🤖 Asking Pollinations AI...")
    # Ask AI to separate words using "|||"
    # This allows us to split them perfectly for the 5 slots
    prompt = "Teach me 5 useful English words. Format exactly: Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning."
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            full_text = response.text
            # Split the text by the separator
            parts = full_text.split("|||")
            # Clean up extra spaces
            clean_parts = [p.strip() for p in parts if p.strip()]
            
            # If AI gave less than 5, fill the rest with backups
            while len(clean_parts) < 5:
                clean_parts.append("Bonus: Review your old words!")
                
            return clean_parts[:5] # Return exactly 5 items
    except:
        pass
    
    # Backup list if AI fails
    return [
        "Resilience - Ability to recover.",
        "Serendipity - Happy accident.",
        "Ephemeral - Short-lived.",
        "Eloquent - Speaks well.",
        "Solitude - Being alone."
    ]

def create_audio(word_list):
    # Create a script reading all 5 words
    script = f"Good morning. 1. {word_list[0]}. 2. {word_list[1]}. 3. {word_list[2]}. 4. {word_list[3]}. 5. {word_list[4]}."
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

def send_complex_template(media_id, word_list):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    print("📤 Sending 5-Word Audio Template...")
    
    # We construct the message with 1 Audio Header + 5 Body Text slots
    data_template = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "template",
        "template": {
            "name": TEMPLATE_NAME,
            "language": {"code": TEMPLATE_LANG},
            "components": [
                # HEADER (The Audio)
                {
                    "type": "header", 
                    "parameters": [{"type": "audio", "audio": {"id": media_id}}]
                },
                # BODY (The 5 Words)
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
    
    r = requests.post(url, headers=headers, json=data_template)
    print(f"Response: {r.json()}")

if __name__ == "__main__":
    words_array = get_content()
    audio_file = create_audio(words_array)
    media_id = upload_media(audio_file)
    
    if media_id:
        send_complex_template(media_id, words_array)
        print("Done!")
    else:
        print("Error uploading audio. Check Token.")
