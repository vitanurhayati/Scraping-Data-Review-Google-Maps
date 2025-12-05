from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time, pandas as pd

options = Options()
options.add_argument('--lang=id')
options.add_argument("accept-language-id-ID, id")

service = Service(r"D:\Study\CV\DA\Analisis Sentimen\Scraping Data\chromedriver-win64\chromedriver.exe")
driver = webdriver.Chrome(service=service, options=options)

driver.get("https://www.google.com/maps/place/Richeese+Factory+Jogja+City+Mall/@-7.7539128,110.3577132,17z/data=!3m1!4b1!4m6!3m5!1s0x2e7a58f5dca375cb:0x35d09bda0d47dd85!8m2!3d-7.7539128!4d110.3602881!16s%2Fg%2F11f33xmqwn?entry=ttu&g_ep=EgoyMDI1MTEyMy4xIKXMDSoASAFQAw%3D%3D")
time.sleep(5)

try:
    nama_tempat = driver.find_element(By.CLASS_NAME, "zvLtDc").text.strip()
except:
    nama_tempat = "Unknown"

try:
    driver.find_element(
        By.XPATH,
        "//button[contains(@aria-label, 'Ulasan') or contains(text(),'Ulasan lainnya') or contains(text(),'More reviews')]"
    ).click()
    time.sleep(5)
except:
    print("[WARNING] Tombol ulasan tidak ditemukan")

try:
    scrollable_div = driver.find_element(
        By.CSS_SELECTOR, "div.m6QErb.DxyBCb.kA9KIf.dS8AEf"
    )
except:
    print("[ERROR] Container ulasan tidak ditemukan")
    driver.quit()
    exit()

reviews, seen = [], set()
last_height = 0

while True:
    for c in driver.find_elements(By.CSS_SELECTOR, 'div.jftiEf'):
        user_el = c.find_elements(By.CLASS_NAME, 'd4r55')
        review_el = c.find_elements(By.CLASS_NAME, 'wiI7pd')
        rating_el = c.find_elements(By.CLASS_NAME, 'kvMYJc')

        if not review_el or not review_el[0].text.strip():
            continue

        user = user_el[0].text if user_el else 'Unknown'
        review = review_el[0].text.strip()
        rating = rating_el[0].get_attribute('aria-label').split()[0] if rating_el else 'Unknown'

        if (user, review) not in seen:
            seen.add((user, review))
            reviews.append({'nama_tempat' : nama_tempat, 'user' : user, 'review' : review, 'rating' : rating})

    driver.execute_script("arguments[0].scrollTo(0, arguments[0].scrollHeight)", scrollable_div)
    time.sleep(2)

    new_height = driver.execute_script("return arguments[0].scrollHeight", scrollable_div)
    if new_height == last_height:
        print("[INFO] Tidak ada tambahan ulasan. Selesai.")
        break

    last_height = new_height

pd.DataFrame(reviews).to_csv('data/ReviewGMapsRicheeseJCM.csv', index=False)
print(f"[INFO] {len(reviews)} ulasan berhasi disimpan")
driver.quit()