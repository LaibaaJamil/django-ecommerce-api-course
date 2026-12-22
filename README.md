# Django Online Store API: a step-by-step course project for beginners

![Tests](https://github.com/LaibaaJamil/django-ecommerce-api-course/actions/workflows/tests.yml/badge.svg)

An online-store **backend** (an API) built with **Python and Django**.
You do **not** need any coding experience. Follow the lessons in order, run every command, and you will see
a real project work on your own computer.

> **What is an API?** It is the "kitchen" of a website or mobile app. The app asks
> ("show me all products"), the API answers with data. This project is that kitchen.

---

## What you will learn

| # | Lesson | You will learn to... |
|---|---|---|
| 0 | [Set up your computer](docs/00-setup.md) | install Python, VS Code and Git |
| 1 | [Run the project](docs/01-run-and-explore.md) | start the project and click around |
| 2 | [The store API](docs/02-rest-api.md) | products, shopping cart, orders, login and permissions |
| 3 | [Uploading files](docs/03-uploading-files.md) | upload product pictures safely |
| 4 | [Sending emails](docs/04-sending-emails.md) | send plain, HTML and attachment emails |
| 5 | [Background tasks](docs/05-background-tasks.md) | run slow jobs without making users wait (Celery) |
| 6 | [Automated testing](docs/06-automated-testing.md) | let the computer check your code (pytest) |
| 7 | [Performance testing](docs/07-performance-testing.md) | find slow code (Locust and Silk) |
| 8 | [Caching](docs/08-caching.md) | make slow pages instant |
| 9 | [Preparing for production](docs/09-production-prep.md) | static files, logging, dev and live settings |
| 10 | [Put it online for free](docs/10-deploy-free-pythonanywhere.md) | deploy to PythonAnywhere (free plan) |
| 11 | [Fixing common errors](docs/11-troubleshooting.md) | get unstuck fast |

Also see [how the code grows](docs/02b-how-the-code-grows.md): the same API written in 6 stages, from simple functions to ViewSets.
See [the system architecture](docs/12-system-architecture.md) for the application boundaries, data model, API map, storefront design, and scale-up plan.

**Live demo:** https://laibajamil.pythonanywhere.com/

### Try it live (no installation needed)
- [Product list](https://laibajamil.pythonanywhere.com/store/products/)
- [Search for rice](https://laibajamil.pythonanywhere.com/store/products/?search=rice)
- [Collections](https://laibajamil.pythonanywhere.com/store/collections/)

```powershell
Invoke-RestMethod -Method Post -Uri https://laibajamil.pythonanywhere.com/auth/users/ -ContentType "application/json" -Body '{"username":"visitor1","password":"Use-a-strong-pass-77","email":"visitor1@example.com"}'
```

This is a free practice server, so it may be slow to wake up. Reading is open to everyone.
To try the logged-in parts, create your own account (PowerShell):
---

## Quick start (about 10 minutes)

You need **Python 3.12**. Not installed yet? Do [Lesson 0](docs/00-setup.md) first.

**1. Download the project** (green **Code** button, then **Download ZIP**, then unzip it). Or with Git:
```bash
git clone https://github.com/LaibaaJamil/django-ecommerce-api-course.git
cd django-ecommerce-api-course
```

**2. Open a terminal in the project folder, then create a private Python box (a "virtual environment")**

Windows (PowerShell):
```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```
Mac / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```
Your prompt now starts with `(venv)`. That means it worked.

> **Have several Pythons on Windows?** Choose 3.12 explicitly: `py -3.12 -m venv venv`.
> Check with `python --version` after activating. It must say `3.12.x`.

**3. Install the packages and create the database**
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_db
```
`seed_db` fills the store with sample products, customers, reviews and orders.

**4. Create your admin account and start the website**
```bash
python manage.py createsuperuser
python manage.py runserver
```

**5. Open** <http://127.0.0.1:8000/> in your browser. You should see the home page. Then try:
- <http://127.0.0.1:8000/store/products/>: the product list
- <http://127.0.0.1:8000/admin/>: the admin panel (use the account from step 4)

Press **Ctrl+C** in the terminal to stop the website.

The sample customers are `ali`, `sara`, `hamza` and `ayesha`, all with the password `Test@12345`.
This is only for learning on your own computer.

---

## What is inside the project?

```
storefront/        settings (common, dev, prod), main URL list, Celery setup
store/             the shop: products, collections, cart, orders, reviews, images
core/              custom user model, home page
playground/        small demo pages for emails, tasks, caching, logging, Silk
locustfiles/       load-test scripts (Lesson 7, 8)
docs/              the lessons
requirements.txt   every package needed for all lessons
manage.py          the command you run everything with
```
Everything works **without** MySQL or Redis. Both are optional extras you can switch on later, and the lessons show how.

---

## Credits and a fair note

I built this while following the course *The Ultimate Django Series* by Mosh Hamedani (Code with Mosh).
This repository contains **my own code and notes**, not his videos, lecture notes or course files.
It is a companion for learning, not a replacement. If you like this project, take his course to hear the
full explanations.

## License

[MIT](LICENSE): you may use and change this code freely.
