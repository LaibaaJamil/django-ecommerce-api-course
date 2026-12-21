# Lesson 0: Set up your computer

You will install three free programs. This takes about 15 minutes.

## 1. Python 3.12 (the language)
1. Go to <https://www.python.org/downloads/> and download **Python 3.12** (any 3.12.x).
2. Run the installer. **Tick the box "Add python.exe to PATH"** at the bottom of the first screen, then click *Install Now*.
3. Check it worked. Open **PowerShell** (press the Windows key, type `PowerShell`, press Enter) and type:
```powershell
python --version
```
You should see `Python 3.12.x`. On Mac or Linux, use `python3 --version`.

If you have **older Pythons installed too**, `python` may show the wrong one. On Windows you can pick a version with `py -3.12` (for example `py -3.12 -m venv venv`).

## 2. VS Code (the editor where you read code)
Download it from <https://code.visualstudio.com/> and install it. When it opens, click the
**Extensions** icon (four squares on the left) and install **Python** (by Microsoft).

## 3. Git (optional, to download and share code)
Download it from <https://git-scm.com/downloads> and install it with the default options.
You can skip Git for now and use the **Download ZIP** button on GitHub.

## Words you will see a lot
| Word | Simple meaning |
|---|---|
| **Terminal / PowerShell** | A window where you type commands |
| **Virtual environment** (`venv`) | A private box of packages for one project, so projects do not disturb each other |
| **Package** | Code written by other people that you install with `pip` |
| **Migration** | A recipe that builds or changes the database tables |
| **Endpoint** | One address of the API, like `/store/products/` |

## How to open the project in VS Code
1. In VS Code choose **File, then Open Folder**, and pick the project folder (the one that has `manage.py`).
2. Open the terminal inside VS Code with **Terminal, then New Terminal**. It already starts in the right folder.

Next: [Lesson 1: Run the project](01-run-and-explore.md)
