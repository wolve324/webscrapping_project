# app.py
from flask import Flask, render_template, request, redirect, url_for
import subprocess
import os
import threading
import json


app = Flask(__name__)

CAPTCHA_IMAGE_PATH = 'static/captcha.png'
CAPTCHA_SOLUTION_FILE = 'captcha_solution.txt'

@app.route('/')
def form():
    return render_template('index.html')

def run_scraper(case_type, case_number, case_year):
    # Clear old captcha solution and image if any
    if os.path.exists(CAPTCHA_SOLUTION_FILE):
        os.remove(CAPTCHA_SOLUTION_FILE)
    if os.path.exists(CAPTCHA_IMAGE_PATH):
        os.remove(CAPTCHA_IMAGE_PATH)

    venv_python = os.path.join(os.getcwd(), 'venv', 'Scripts', 'python.exe')
    subprocess.run([venv_python, 'scraper.py', case_type, case_number, case_year])

    
@app.route('/submit', methods=['POST'])
def submit():
    case_type = request.form['case_type']
    case_number = request.form['case_number']
    case_year = request.form['case_year']

    # Run scraper in a background thread to avoid blocking Flask
    threading.Thread(target=run_scraper, args=(case_type, case_number, case_year)).start()

    # Redirect user immediately to captcha page
    return redirect(url_for('captcha'))



@app.route('/captcha', methods=['GET', 'POST'])
def captcha():
    if request.method == 'POST':
        solution = request.form.get('captcha_solution', '').strip()
        if solution:
            with open(CAPTCHA_SOLUTION_FILE, 'w') as f:
                f.write(solution)
            return "<p>CAPTCHA solution received! Please wait while scraping continues.</p>"
        else:
            return "<p>Please enter the CAPTCHA solution.</p>"

    # GET request
    if not os.path.exists(CAPTCHA_IMAGE_PATH):
        return "<p>CAPTCHA image not ready yet. Please refresh this page in a moment.</p>"

    captcha_img_url = url_for('static', filename='captcha.png')
    return render_template('captcha.html', captcha_img_url=captcha_img_url)




@app.route('/results')
def results():
    # Load scraped data from JSON
    if os.path.exists("results.json"):
        with open("results.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {}

    return render_template("results.html", data=data)

if __name__ == '__main__':
    app.run(debug=True)
