import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLScUxd6QKAnyaCb4rsAwYGiQdOivEOaqx5wsXrxG3cZIqIkFZg/viewform"
NUM_SUBMISSIONS = 150  # Tổng số lần submit
BATCH_SIZE = 30        # Số submit 1 batch
BATCH_DELAY = 120      # Thời gian nghỉ giữa batch (giây)

# ---------------- Driver setup ----------------
def setup_driver(proxy=None):
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--window-size=1920,1080")
    
    if proxy:
        chrome_options.add_argument(f'--proxy-server={proxy}')

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    driver.implicitly_wait(10)
    return driver

# ---------------- Click JS an toàn ----------------
def safe_click_js(driver, element, retries=5):
    for _ in range(retries):
        try:
            driver.execute_script("arguments[0].scrollIntoView({block:'center', behavior:'smooth'});", element)
            driver.execute_script("arguments[0].click();", element)
            time.sleep(random.uniform(0.3, 0.8))
            return True
        except:
            time.sleep(0.5)
    return False

# ---------------- Trang 1 ----------------
def fill_page1(driver):
    # Lấy tất cả câu hỏi
    questions = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.XPATH, "//div[@role='listitem']"))
    )

    # Câu 1: Tuổi
    radios1 = questions[0].find_elements(By.XPATH, ".//div[@role='radio']")
    safe_click_js(driver, random.choice(radios1))

    # Câu 2: Nghề nghiệp
    radios2 = questions[1].find_elements(By.XPATH, ".//div[@role='radio']")
    safe_click_js(driver, random.choice(radios2))

    # Câu 3: Sử dụng dịch vụ (bỏ "Chưa từng sử dụng")
    radios3 = questions[2].find_elements(By.XPATH, ".//div[@role='radio']")
    safe_click_js(driver, random.choice([r for r in radios3 if r.get_attribute("aria-label") != "Chưa từng sử dụng"]))

    # Click Next
    next_btn = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='Tiếp']/ancestor::div[@role='button']"))
    )
    driver.execute_script(f"window.scrollBy(0, {random.randint(50,150)});")
    safe_click_js(driver, next_btn)
    time.sleep(random.uniform(1,2))

# ---------------- Trang 2 ----------------
def fill_page2(driver):
    driver.execute_script("window.scrollTo(0,0);")
    time.sleep(random.uniform(0.5, 1.5))

    questions = driver.find_elements(By.XPATH, "//div[@role='listitem']")
    for q in questions:
        try:
            # Radio
            radios = q.find_elements(By.XPATH, ".//div[@role='radio']")
            if radios:
                safe_click_js(driver, random.choice(radios))
                continue

            # Checkbox
            checkboxes = q.find_elements(By.XPATH, ".//div[@role='checkbox']")
            if checkboxes:
                selected = random.sample(checkboxes, k=random.randint(1, min(3, len(checkboxes))))
                for c in selected:
                    safe_click_js(driver, c)
        except:
            continue

    # Click Next
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    next_btn = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='Tiếp']/ancestor::div[@role='button']"))
    )
    driver.execute_script(f"window.scrollBy(0, {random.randint(50,150)});")
    safe_click_js(driver, next_btn)
    time.sleep(random.uniform(1,2))

# ---------------- Trang 3 (Submit) ----------------
def click_submit(driver):
    submit_selectors = [
        "//div[@role='button' and @jsname='M2UYVd']",
        "//div[@role='button' and @aria-label='Submit']",
        "//span[normalize-space(text())='Gửi']/ancestor::div[@role='button']"
    ]
    for sel in submit_selectors:
        try:
            element = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, sel)))
            driver.execute_script(f"window.scrollBy(0, {random.randint(50,150)});")
            safe_click_js(driver, element)
            time.sleep(random.uniform(1.5, 3))
            return True
        except:
            continue
    return False

# ---------------- Main ----------------
if __name__ == "__main__":
    driver = setup_driver()  # Nếu muốn proxy: setup_driver(proxy="http://IP:PORT")
    try:
        for batch_start in range(1, NUM_SUBMISSIONS+1, BATCH_SIZE):
            batch_end = min(batch_start + BATCH_SIZE - 1, NUM_SUBMISSIONS)
            for i in range(batch_start, batch_end+1):
                print(f"=== BẮT ĐẦU SUBMISSION #{i} ===")
                try:
                    driver.get(FORM_URL)
                    time.sleep(random.uniform(1,2))

                    fill_page1(driver)
                    fill_page2(driver)
                    click_submit(driver)

                    print(f"✓ Hoàn thành submission #{i}\n")
                    time.sleep(random.uniform(2,5))  # Delay giữa các lần submit
                except Exception as e:
                    print(f"✗ Lỗi submission #{i}: {e}")
                    continue
            print(f"=== Đã hoàn thành batch {batch_start}-{batch_end}, đợi {BATCH_DELAY} giây trước batch tiếp theo ===")
            time.sleep(BATCH_DELAY)
    finally:
        driver.quit()
