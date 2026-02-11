# 📚 Automated WhatsApp Vocabulary Agent

An automated AI agent that sends **5 advanced English vocabulary words** along with **audio pronunciation** to your WhatsApp every morning. 

It runs entirely for **FREE** using GitHub Actions, Pollinations AI, and the WhatsApp Cloud API. No server or credit card required.

---

## 🚀 Features
- **100% Free:** Uses the WhatsApp Free Tier and Open-Source AI.
- **Fully Automated:** Runs on a schedule (Cron Job) via GitHub Actions.
- **AI-Powered:** Fetches fresh, non-repeating words daily using **Pollinations.ai**.
- **Audio Pronunciation:** Generates voice notes using `gTTS` (Google Text-to-Speech).
- **Smart Delivery:** Uses WhatsApp Templates to ensure delivery even outside the 24-hour window.

---

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Automation:** GitHub Actions (Ubuntu Runner)
- **AI Model:** Pollinations.ai (OpenAI/GPT Wrapper)
- **Messaging:** WhatsApp Cloud API (Meta)
- **Audio:** gTTS Library

---

## ⚙️ Setup Guide

### 1. Meta (WhatsApp) Configuration
1. Create an app on [Meta for Developers](https://developers.facebook.com/).
2. Add the **WhatsApp** product.
3. Generate a **Permanent Access Token** (System User) to avoid daily expiration.
4. **Create a Template:**
   - **Category:** Marketing
   - **Name:** `vocab_list_5`
   - **Language:** English (US)
   - **Body:**
     ```text
     Good morning! Here are your 5 daily words:

     1. {{1}}
     2. {{2}}
     3. {{3}}
     4. {{4}}
     5. {{5}}

     Happy Learning!
     ```

### 2. GitHub Secrets
Go to your Repository **Settings** -> **Secrets and variables** -> **Actions** and add these 3 secrets:

| Secret Name | Value |
| :--- | :--- |
| `WHATSAPP_TOKEN` | Your Permanent System User Token (starts with `EAA...`) |
| `PHONE_NUMBER_ID` | Found in WhatsApp API Setup (e.g., `1005...`) |
| `RECIPIENT_NUMBER` | Your phone number with country code (e.g., `919999999999`) |

### 3. Schedule Configuration
The bot uses a Cron timer in `.github/workflows/daily_bot.yml`.
Default is set to **8:00 AM IST** (02:30 UTC).

```yaml
on:
  schedule:
    - cron: '30 2 * * *'# 📚 Automated WhatsApp Vocabulary Agent

An automated AI agent that sends **5 advanced English vocabulary words** along with **audio pronunciation** to your WhatsApp every morning. 

It runs entirely for **FREE** using GitHub Actions, Pollinations AI, and the WhatsApp Cloud API. No server or credit card required.

---

## 🚀 Features
- **100% Free:** Uses the WhatsApp Free Tier and Open-Source AI.
- **Fully Automated:** Runs on a schedule (Cron Job) via GitHub Actions.
- **AI-Powered:** Fetches fresh, non-repeating words daily using **Pollinations.ai**.
- **Audio Pronunciation:** Generates voice notes using `gTTS` (Google Text-to-Speech).
- **Smart Delivery:** Uses WhatsApp Templates to ensure delivery even outside the 24-hour window.

---

## 🛠️ Tech Stack
- **Language:** Python 3.x
- **Automation:** GitHub Actions (Ubuntu Runner)
- **AI Model:** Pollinations.ai (OpenAI/GPT Wrapper)
- **Messaging:** WhatsApp Cloud API (Meta)
- **Audio:** gTTS Library

---

## ⚙️ Setup Guide

### 1. Meta (WhatsApp) Configuration
1. Create an app on [Meta for Developers](https://developers.facebook.com/).
2. Add the **WhatsApp** product.
3. Generate a **Permanent Access Token** (System User) to avoid daily expiration.
4. **Create a Template:**
   - **Category:** Marketing
   - **Name:** `vocab_list_5`
   - **Language:** English (US)
   - **Body:**
     ```text
     Good morning! Here are your 5 daily words:

     1. {{1}}
     2. {{2}}
     3. {{3}}
     4. {{4}}
     5. {{5}}

     Happy Learning!
     ```

### 2. GitHub Secrets
Go to your Repository **Settings** -> **Secrets and variables** -> **Actions** and add these 3 secrets:

| Secret Name | Value |
| :--- | :--- |
| `WHATSAPP_TOKEN` | Your Permanent System User Token (starts with `EAA...`) |
| `PHONE_NUMBER_ID` | Found in WhatsApp API Setup (e.g., `1005...`) |
| `RECIPIENT_NUMBER` | Your phone number with country code (e.g., `919999999999`) |

### 3. Schedule Configuration
The bot uses a Cron timer in `.github/workflows/daily_bot.yml`.
Default is set to **8:00 AM IST** (02:30 UTC).

```yaml
on:
  schedule:
    - cron: '30 2 * * *'
