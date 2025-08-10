# Court Case Details Automation

This project is a Flask-based web application that automates fetching Indian court case details from the official eCourts portal.  
It allows users to enter
- case type
- case number
- case year

and the backend scraper fetches:

- Case metadata
- Orders/Judgments
- Other relevant details  

### CAPTCHA solving
 To Deal with captcha it takes the screenshot of captcha iage and renders it to the userswebpage ( as for now user has to refresh the page but we will improve)
The user enters the captcha on user's webpage.
The solution is saved in text file which is send as input at input_section  for captcha



##  Tech used
- **Backend:** Python, Flask
- **Scraping:** Selenium,
- **Frontend:** HTML, CSS 
- **Version Control:** Git & GitHub

---

##  Project Structure
```plaintext
intern_project/
│
|__ app.py                 # Main Flask application
|__ scraper.py             # Selenium-based scraper
|__ chromdriver
|__ templates/
    |__ index.html         # Web form UI
    |__captcha.html        # Captcha Input UI
|__ static/
    |__case_style          # To style
    └── captcha.png        # Latest downloaded CAPTCHA
|__  requirements.txt       # Python dependencies
|__ captcha_solution.txt
|__ result.json
|__ license
└── README.md              # Project documentation
