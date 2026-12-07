# Demo Video Script (about 2-3 minutes)

## How to record (free)
- **Windows:** press `Win + G` (Xbox Game Bar) -> click the record button. Or use **OBS Studio** or **Loom**.
- Open your **live website** (or `http://127.0.0.1:5000`), use a full-screen browser window, and close other tabs.
- Speak slowly. Do not worry about small mistakes.

## Where to put the video
Upload to **YouTube (Unlisted)** or **Google Drive (Anyone with the link -> Viewer)**, then paste the link into `README.md` (the "Demo video" line) and into your submission.

## Script

**0:00 - Intro (15 s)**
"Hi, I'm <your name>. This is my Python capstone project: an Expense Tracker built with Flask and SQLite. It lets you record expenses, set budgets and see where your money goes."

**0:15 - Dashboard (30 s)**
Show the dashboard. "The dashboard shows total spending, number of transactions, average per day and the top category. Here is spending by category and the last six months. I can change the month at the top." Pick another month.

**0:45 - Budgets (20 s)**
"These bars show budgets. Green is on track, orange means over 80 percent, red means over budget." Click **Edit** and show the budgets page.

**1:05 - Add expense (30 s)**
Click **+ Add**. First submit with an empty description and an amount of `abc` to show validation messages. Then enter a real expense (for example 450, Food, Dinner, today, UPI) and save. "The input is validated and saved to the SQLite database."

**1:35 - List, filter, edit, delete (30 s)**
Open **Expenses**. Search for a word, filter by category, then **Edit** one expense and **Delete** another. Click **Export CSV**.

**2:05 - Code and quality (30 s)**
Show VS Code or GitHub. "The code is split into layers: routes, services, repository and validators. All SQL is in one file with parameterised queries. There is logging to `logs/app.log`, custom exceptions, CSRF protection, and 34 automated tests." Run `python -m unittest discover tests` and show the OK result.

**2:35 - Close (10 s)**
"The project is deployed live and the code is on GitHub. Thank you for watching."
