import os
import requests
import google.generativeai as genai
from gtts import gTTS

# --- LOAD SECRETS ---
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 
TEMPLATE_NAME = "daily_vocab" # Must match your template name

# 1. ASK THE AI FOR WORDS
def get_content():
    genai.configure(api_key=GEMINI_KEY)
    model = genai.GenerativeModel("gemini-1.5-flash")
    
    # Prompt for the written text
    text_prompt = """
    Teach me 5 advanced English words.
    Format as a clean list.
    For each word: Word - Meaning - Short Sentence.
    Do NOT use asterisks (*) or bold text.
    """
    response = model.generate_content(text_prompt)
    clean_text = response.text

    # Prompt for the audio script (spoken slowly)
    audio_prompt = f"""
    Read this list clearly for a student.
    Read the word, pause for 1 second, read the meaning.
    Text: {clean_text}
    """
    audio_resp = model.generate_content(audio_prompt)
    return clean_text, audio_resp.text

# 2. CREATE THE MP3 FILE
def create_audio(script):
    tts = gTTS(text=script, lang='en', slow=False) 
    filename = "lesson.mp3"
    tts.save(filename)
    return filename

# 3. UPLOAD AUDIO TO WHATSAPP
def upload_media(filename):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/media"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}
    files = {
        'file': (filename, open(filename, 'rb'), 'audio/mpeg'),
        'type': (None, 'audio/mpeg'),
        'messaging_product': (None, 'whatsapp')
    }
    response = requests.post(url, headers=headers, files=files)
    return response.json()['id'] # We need this ID for the message

# 4. SEND THE MESSAGE (AUDIO + TEXT)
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
                    "type": "header", # The Audio File
                    "parameters": [{"type": "audio", "audio": {"id": media_id}}]
                },
                {
                    "type": "body", # The Text List
                    "parameters": [{"type": "text", "text": message_text[:1000]}]
                }
            ]
        }
    }
    response = requests.post(url, headers=headers, json=data)
    print("Sent!", response.json())

if __name__ == "__main__":
    print("Generating...")
    text_data, audio_script = get_content()
    
    print("Recording Voice...")
    audio_file = create_audio(audio_script)
    
    print("Uploading...")
    media_id = upload_media(audio_file)
    
    print("Sending...")
    send_whatsapp(media_id, text_data)
