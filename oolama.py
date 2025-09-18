import os
import time
import threading
from collections import defaultdict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from langchain_ollama import OllamaLLM

# ---------- PATH SETUP ----------
CHROMEDRIVER_PATH = os.path.join(os.getcwd(), "chromedriver.exe")
TEMP_PROFILE_PATH = os.path.join(os.getcwd(), "whatsapp_temp_profile")
os.makedirs(TEMP_PROFILE_PATH, exist_ok=True)

# ---------- OLLAMA SETUP ----------
ollama = OllamaLLM(model="llama3.2:latest")

# ---------- CHROME OPTIONS ----------
chrome_options = Options()
chrome_options.add_argument(f"--user-data-dir={TEMP_PROFILE_PATH}")
chrome_options.add_argument("--start-maximized")
chrome_options.add_argument("--remote-debugging-port=9222")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_experimental_option("excludeSwitches", ["enable-logging"])

# ---------- START CHROME ----------
service = Service(CHROMEDRIVER_PATH)
driver = webdriver.Chrome(service=service, options=chrome_options)

# ---------- OPEN WHATSAPP WEB ----------
driver.get("https://web.whatsapp.com/")
print("📱 WhatsApp Web opened. Scan QR if needed...")

wait = WebDriverWait(driver, 120)
try:
    wait.until(EC.presence_of_element_located((By.XPATH, "//div[@role='textbox']")))
    print("✅ Logged in!")
except:
    driver.quit()
    raise SystemExit(1)

# ---------- MESSAGE TRACKING ----------
processed_messages = set()
chat_histories = defaultdict(list)

# ---------- LANGUAGE DETECTION ----------
def detect_language(text):
    """Detect Urdu script, English, or Roman Urdu."""
    for ch in text:
        if "\u0600" <= ch <= "\u06FF":
            return "urdu"

    roman_keywords = ["ap", "hain", "kaise", "kya", "mein", "tum", "acha", "allah", "bhai"]
    text_lower = text.lower()
    if any(word in text_lower for word in roman_keywords):
        return "roman-urdu"

    return "english"

# ---------- HELPER FUNCTIONS ----------
def safe_click(element):
    try:
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        try:
            element.click()
        except:
            driver.execute_script("arguments[0].click();", element)
        time.sleep(0.2)
    except:
        pass  # no printing

def send_reply_to_chat(text):
    try:
        message_box = driver.find_element(By.XPATH, "//div[@contenteditable='true'][@data-tab='10']")
        message_box.click()
        message_box.send_keys(text)
        message_box.send_keys("\n")
        time.sleep(0.3)
    except:
        pass  # no printing

def generate_reply(chat_title, user_message):
    try:
        lang = detect_language(user_message)

        chat_histories[chat_title].append(f"User: {user_message}")
        history_text = "\n".join(chat_histories[chat_title][-8:])

        if lang == "urdu":
            prompt = f"""
تم ایک عام دوست ہو جو واٹس ایپ پر چیٹ کر رہا ہے۔
جواب ہمیشہ اردو میں دو اور لہجہ عام دوستانہ رکھو۔
چھوٹے، دوستانہ اور کبھی کبھی مزاحیہ جملے استعمال کرو۔

اب تک گفتگو:
{history_text}

اب اردو میں جواب دو:
Bot:"""

        elif lang == "roman-urdu":
            prompt = f"""
You are a casual human friend chatting on WhatsApp.
The user writes Urdu in English letters (Roman Urdu).
Reply back also in Roman Urdu (English letters but Urdu style).
Keep it short, casual, friendly like WhatsApp.

Conversation so far:
{history_text}

Now reply in Roman Urdu (English letters):
Bot:"""

        else:  # English
            prompt = f"""
You are a casual human friend chatting on WhatsApp. 
Always reply in English, natural and friendly.
Keep it short, casual, sometimes funny.

Conversation so far:
{history_text}

Now reply in English:
Bot:"""

        reply_text = ollama.predict(prompt).strip()
        chat_histories[chat_title].append(f"Bot: {reply_text}")
        return reply_text

    except:
        return None  # don't print errors

# ---------- MAIN LOOP ----------
try:
    while True:
        chats = driver.find_elements(By.XPATH, "//div[@role='row']")

        for chat in chats:
            try:
                safe_click(chat)
                title_elem = chat.find_element(By.XPATH, ".//span[@dir='auto']")
                chat_title = title_elem.get_attribute("title")

                messages = driver.find_elements(
                    By.XPATH, "//div[contains(@class,'message-in')]//span[@dir='ltr']"
                )

                if messages:
                    last_msg = messages[-1].text.strip()

                    if last_msg and (chat_title, last_msg) not in processed_messages:
                        processed_messages.add((chat_title, last_msg))

                        def worker():
                            reply = generate_reply(chat_title, last_msg)
                            if reply:
                                # ✅ Print both user message and bot reply
                                print(f"User: {last_msg}")
                                print(f"Bot: {reply}\n")
                                send_reply_to_chat(reply)

                        threading.Thread(target=worker, daemon=True).start()

            except:
                continue

        time.sleep(1)

except KeyboardInterrupt:
    pass

finally:
    driver.quit()
