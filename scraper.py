from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import NoSuchElementException
from PIL import Image
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import json
import sys
import time
import io
import os
import html
import re

# Args: case_type case_number case_year
case_type = sys.argv[1]
case_number = sys.argv[2]
case_year = sys.argv[3]

options = Options()
options.add_argument("--start-maximized")

service = Service("chromedriver.exe")
driver = webdriver.Chrome(service=service, options=options)
wait = WebDriverWait(driver, 30)

# Step 1: Go to site
driver.get("https://services.ecourts.gov.in/ecourtindia_v6/")

# Step 3: Click "Case Status"
case_status_tab = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Case Status")))
case_status_tab.click()
time.sleep(2)
# Step 2: Close modal if exists
close_button = WebDriverWait(driver, 80).until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn-close[data-bs-dismiss='modal']")))
close_button.click()

# Step 3: Select state, district, court
time.sleep(2)
Select(wait.until(EC.presence_of_element_located((By.ID, "sess_state_code")))).select_by_visible_text("Haryana")
time.sleep(2)
Select(driver.find_element(By.ID, "sess_dist_code")).select_by_visible_text("Faridabad")
time.sleep(2)
court_select = Select(wait.until(EC.presence_of_element_located((By.ID, "court_complex_code"))))
court_select.select_by_value("1140023@1,2,3@N")

time.sleep(2)
# Step 5: Click "Case Number"
case_number_tab = wait.until(EC.element_to_be_clickable((By.ID, "casenumber-tabMenu")))
case_number_tab.click()

# Step 6: Fill case details
# Wait for the select element to be present

select_elem = wait.until(EC.presence_of_element_located((By.ID, "case_type")))
time.sleep(2)
# Wait until the desired option is present inside the select dropdown
wait.until(lambda d: d.find_element(By.CSS_SELECTOR, f"#case_type option[value='{case_type}']"))
time.sleep(2)
select_element = Select(driver.find_element(By.ID, "case_type"))
select_element.select_by_value(case_type)
time.sleep(2)
case_number_input = wait.until(EC.element_to_be_clickable((By.ID, "search_case_no")))
case_number_input.send_keys(case_number)
time.sleep(2)
driver.find_element(By.ID, "rgyear").send_keys(case_year)

#step 7 : resolve captcha 
# ===== NEW CAPTCHA handling logic starts here =====
def wait_for_captcha_solution(filepath='captcha_solution.txt', timeout=300):
    print("Waiting for CAPTCHA solution...")
    start = time.time()
    while time.time() - start < timeout:
        try:
            with open(filepath, 'r') as f:
                solution = f.read().strip()
                if solution:
                    print(f"Received CAPTCHA solution: {solution}")
                    return solution
        except FileNotFoundError:
            pass
        time.sleep(2)
    raise TimeoutError("CAPTCHA solution not received in time.")


# Try to find the captcha image element on the page - adjust selector accordingly
captcha_img = wait.until(EC.visibility_of_element_located((By.ID, "captcha_image")))
time.sleep(2)
captcha_img.screenshot('static/captcha.png')


# Wait for captcha solution from user via flask
captcha_solution = wait_for_captcha_solution()

    # Find captcha input box and fill the solution (adjust selector)
captcha_input = driver.find_element(By.ID, "case_captcha_code")
captcha_input.clear()
captcha_input.send_keys(captcha_solution)

# ===== NEW CAPTCHA handling logic ends here =====
def close_popup_if_present():
    try:
        close_btn = driver.find_element(By.CSS_SELECTOR, "button.btn-close[data-bs-dismiss='modal']")
        if close_btn.is_displayed():
            print("Popup detected, closing it...")
            close_btn.click()
            # Wait a bit for popup to close
            time.sleep(1)
            return True
    except NoSuchElementException:
        pass
    return False

# After captcha input and page reload, before clicking Go:
if close_popup_if_present():
    print("Popup closed before clicking Go button")

time.sleep(5)

#srep 8 submit
go_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@onclick='submitCaseNo();']")))
go_button.click()

view_link = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "View")))
view_link.click()

case_div = wait.until(EC.presence_of_element_located((By.ID, "CScaseNumber")))


# Wait for parties container or hearing dates container to appear
details_section = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "table.table-bordered.Petitioner_Advocate_table")))

petitioner_rows = driver.find_elements(By.CSS_SELECTOR, "table.Petitioner_Advocate_table tbody tr td")
petitioners = [row.text.strip() for row in petitioner_rows]

# Extract Respondents
respondent_rows = driver.find_elements(By.CSS_SELECTOR, "table.Respondent_Advocate_table tbody tr td")
respondents = [row.text.strip() for row in respondent_rows]

filing_date_td = driver.find_element(By.CSS_SELECTOR, "td.fw-bold")
filing_date = filing_date_td.text.strip()

try:
    next_hearing_date = driver.find_element(By.CSS_SELECTOR, "td.fw-bold").text.strip()
except Exception:
    next_hearing_date = None
pdf_links = driver.find_elements(By.XPATH, "//a[contains(@onclick, 'displayPdf')]")

for link in pdf_links:
    onclick_text = link.get_attribute("onclick")
    # Extract the argument inside displayPdf('...')
    match = re.search(r"displayPdf\('([^']+)'\)", onclick_text)
    if match:
        raw_url = match.group(1)
        # HTML entities (&amp;) are encoded, decode them:
        decoded_url = html.unescape(raw_url)
        # decoded_url will be something like:
        # "home/display_pdf&filename=/orders/2024/200100001002024_6.pdf&caseno=CA/100/2024&court_code=1&appFlag=&normal_v=1"

        # You can reconstruct full URL if you know base domain, e.g.
        base_url = "https://services.ecourts.gov.in/ecourtindia_v6/"  # change if different
        full_pdf_url = base_url + decoded_url.replace("&", "&")
        
results = {
    "petitioners": petitioners,
    "respondents": respondents,
    "filing_date": filing_date,
    "next_hearing_date": next_hearing_date,
    "pdf_links": full_pdf_url,
}

with open("results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)
driver.quit()

