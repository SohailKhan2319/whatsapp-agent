import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from langchain_google_genai import ChatGoogleGenerativeAI

# ---------- PATH SETUP ----------
CHROMEDRIVER_PATH = os.path.join(os.getcwd(), "chromedriver.exe")
TEMP_PROFILE_PATH = os.path.join(os.getcwd(), "whatsapp_temp_profile")
os.makedirs(TEMP_PROFILE_PATH, exist_ok=True)

# ---------- GEMINI SETUP ----------
GEMINI_API_KEY = "AIzaSyCbrjQZuoRy_Xng77IDGJjuooNDUpiqFaM"
gemini = ChatGoogleGenerativeAI(model="gemini-1.5-pro", api_key=GEMINI_API_KEY)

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

# Wait until chat input box appears
try:
    wait.until(EC.presence_of_element_located((By.XPATH, "//div[@role='textbox']")))
    print("✅ Logged in!")
except:
    print("⚠️ WhatsApp login not detected. Scan QR manually.")
    driver.quit()
    raise SystemExit(1)

# ---------- MESSAGE TRACKING ----------
processed_messages = set()  # To store messages we've replied to

# ---------- HELPER FUNCTIONS ----------
def safe_click(element):
    """Scroll element into view and click safely."""
    try:
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        try:
            element.click()
        except:
            driver.execute_script("arguments[0].click();", element)
        time.sleep(0.3)
    except Exception as e:
        print("⚠️ Could not click element:", e)

def send_reply(chat_element, text):
    """Send reply to a specific chat element."""
    try:
        safe_click(chat_element)
        message_box = driver.find_element(By.XPATH, "//div[@role='textbox']")
        message_box.send_keys(text)
        message_box.send_keys("\n")
    except Exception as e:
        print("⚠️ Error sending reply:", e)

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

                for msg in messages:
                    text = msg.text.strip()
                    if text and (chat_title, text) not in processed_messages:
                        processed_messages.add((chat_title, text))
                        print(f"📩 New message from {chat_title}: {text}")

                        try:
                            response = gemini.invoke(text)
                            reply_text = response.content
                        except Exception as e:
                            if "ResourceExhausted" in str(e):
                                reply_text = "⚠️ Sorry, API quota exceeded. Try later."
                            else:
                                reply_text = "⚠️ Gemini error."

                        print(f"🤖 Replying: {reply_text}")
                        send_reply(chat, reply_text)

            except Exception:
                continue

        time.sleep(2)

except KeyboardInterrupt:
    print("🛑 Exiting...")

finally:
    driver.quit()
