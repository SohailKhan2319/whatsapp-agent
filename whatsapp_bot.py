# whatsapp_bot.py
# WhatsApp auto-reply bot using Selenium + Google Gemini
# Make sure chromedriver.exe is in the same folder as this script

import os
import time
import google.generativeai as genai
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --------- CONFIG: Gemini API key ----------
GEMINI_API_KEY = "AIzaSyD9OuoGy-fgcRwTuomWsWAWbE2zb-STF0A"   # 👈 replace with your Gemini API key
# -------------------------------------------

# Path to chromedriver.exe in same folder
CHROMEDRIVER_PATH = os.path.join(os.getcwd(), "chromedriver.exe")

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-pro")   # ✅ stable model

# Chrome options (persist login session so you don’t scan QR every time)
chrome_options = Options()
profile_dir = os.path.join(os.getcwd(), "chrome_profile")
chrome_options.add_argument(f"--user-data-dir={profile_dir}")

# Start Chrome
service = Service(CHROMEDRIVER_PATH)
driver = webdriver.Chrome(service=service, options=chrome_options)

# Open WhatsApp Web
driver.get("https://web.whatsapp.com/")
print("📱 WhatsApp Web opened. Please scan the QR code with your phone if needed...")

# Wait for WhatsApp to log in
wait = WebDriverWait(driver, 120)
try:
    wait.until(EC.presence_of_element_located((By.XPATH, "//div[@title='Type a message']")))
    print("✅ Logged in to WhatsApp Web (message box found). Bot starting...")
except Exception:
    print("⚠️ Timeout waiting for WhatsApp login. Restart the script after scanning QR.")
    driver.quit()
    raise SystemExit(1)

# Keep track of last message handled
last_handled_text = None

def ask_gemini(prompt_text):
    """Send text to Gemini and return reply string."""
    try:
        response = model.generate_content([prompt_text])

        # Try multiple ways to extract reply
        if hasattr(response, "text") and response.text:
            return response.text.strip()
        elif hasattr(response, "candidates") and response.candidates:
            parts = response.candidates[0].content.parts
            if parts and hasattr(parts[0], "text"):
                return parts[0].text.strip()

        return "Sorry, I didn't understand that."
    except Exception as e:
        print("⚠️ Gemini API error:", e)
        return "Sorry, I can't reply right now."


# Main loop
try:
    while True:
        try:
            # Find all incoming messages (stable selector)
            incoming_elements = driver.find_elements(
                By.XPATH, "//div[contains(@class,'message-in')]//span[@class='selectable-text']"
            )

            last_incoming = incoming_elements[-1].text.strip() if incoming_elements else ""

            # Debug: print all messages detected
            if incoming_elements:
                print("📥 All incoming messages:", [el.text for el in incoming_elements])

            # Reply if new message
            if last_incoming and last_incoming != last_handled_text:
                last_handled_text = last_incoming
                print("📩 New incoming message:", last_incoming)

                # Gemini AI reply
                reply_text = ask_gemini(last_incoming)
                if not reply_text:
                    reply_text = "Sorry, I couldn't generate a reply."

                print("🤖 Gemini replied:", reply_text)

                # Type reply
                input_box = wait.until(
                    EC.presence_of_element_located((By.XPATH, "//div[@title='Type a message']"))
                )
                input_box.click()
                input_box.send_keys(reply_text)
                input_box.send_keys(Keys.ENTER)
                print("✅ Replied to chat.")

            time.sleep(3)  # check every 3s

        except Exception as inner_e:
            print("⚠️ Loop error (recovering):", inner_e)
            time.sleep(5)

except KeyboardInterrupt:
    print("🛑 Interrupted by user — quitting.")
finally:
    driver.quit()
