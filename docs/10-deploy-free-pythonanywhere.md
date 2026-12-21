# Lesson 10: Put your project online for free (PythonAnywhere)

**PythonAnywhere** has a free "Beginner" plan with no credit card. Your site will live at
`https://YOUR-USERNAME.pythonanywhere.com`.

## Know the limits first (free plan)
- **One** web app, with one worker, at the `pythonanywhere.com` address (no custom domain).
- **No MySQL** for new free accounts. This project uses **SQLite**, which is fine for a demo.
- **No Redis, no background worker.** So tasks run immediately and the cache lives in memory. That is exactly the "no Redis" mode of this project.
- Only a small daily amount of computing time (**100 CPU seconds**) and 512 MB of disk. **Do not load-test your live site.**
- Outgoing internet is limited to an allowed list of sites.
- A free web app **expires after 1 month** unless you open the **Web** tab and click the button that extends it ("Run until 1 month from today"). Do it once a month.

These facts come from PythonAnywhere's public pages and can change. Check <https://www.pythonanywhere.com/pricing/>. Button names can also change a little.

## Before you start
1. Your code must be on GitHub (a **public** repository is the simplest).
2. Make sure `requirements-deploy.txt` is in your repository. It is a short list that fits the free disk.

## Step by step
**1. Create the account.** Go to <https://www.pythonanywhere.com/>, choose **Create a Beginner account**, and pick a username carefully:
it becomes part of your web address.

**2. Open a Bash console.** Dashboard, then the **Consoles** tab, then **Bash**.

**3. Download your code** (replace the two words in capitals):
```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPO.git storefront
cd storefront
```
**4. Create a virtual environment and install the packages:**
```bash
mkvirtualenv storefront-env --python=python3.12
pip install -r requirements-deploy.txt
```
**5. Make a secret key and copy it** (you need it twice):
```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```
**6. Create the web app.** Go to the **Web** tab, click **Add a new web app**, then **Next**, choose **Manual configuration**
(not "Django"), and choose **Python 3.12**.

**7. Tell it where things are** (still on the Web tab). Replace `USERNAME` with yours:
- **Source code:** `/home/USERNAME/storefront`
- **Virtualenv:** `/home/USERNAME/.virtualenvs/storefront-env`

**8. Edit the WSGI file.** On the Web tab, click the link to the **WSGI configuration file**. Delete everything in it and paste this
(change `USERNAME` and the secret key):
```python
import os
import sys

path = '/home/USERNAME/storefront'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'storefront.settings.prod'
os.environ['SECRET_KEY'] = 'PASTE-YOUR-SECRET-KEY-HERE'
os.environ['ALLOWED_HOSTS'] = 'USERNAME.pythonanywhere.com'
os.environ['USE_HTTPS'] = '1'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```
Save the file. **This file is on PythonAnywhere only. It is not in your GitHub repository, and your secret key must never be in GitHub.**

**9. Prepare the database and static files.** Back in the Bash console (the virtualenv is active; if not, run `workon storefront-env`).
Use the same values as in the WSGI file:
```bash
export DJANGO_SETTINGS_MODULE=storefront.settings.prod
export SECRET_KEY='PASTE-YOUR-SECRET-KEY-HERE'
export ALLOWED_HOSTS=USERNAME.pythonanywhere.com
export SEED_PASSWORD='choose-a-strong-demo-password'

python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed_db
python manage.py createsuperuser
```
`seed_db` creates the demo store data. The demo customers get the password you put in `SEED_PASSWORD`.

**10. Uploaded pictures (optional).** On the Web tab, in **Static files**, add: URL `/media/`, directory `/home/USERNAME/storefront/media`.
Uploads do not appear on the live site without this.

**11. Reload.** On the Web tab, click the big green **Reload** button. Visit `https://USERNAME.pythonanywhere.com/`.

## Check that it works
- The home page has its style.
- `/store/products/` shows the products.
- `/admin/` lets you log in with your superuser.
- `/silk/` shows "Not Found" (good, developer tools are off).

If you see an error page, open the **Error log** link on the Web tab. It tells you exactly what went wrong
(a missing environment variable is the most common reason).

## Update the live site later
```bash
cd ~/storefront
git pull
python manage.py migrate
python manage.py collectstatic --noinput
```
(first `export` the same four variables as in step 9), then click **Reload** on the Web tab.

## Safety checklist
- [ ] `SECRET_KEY` is only in the PythonAnywhere WSGI file, never in GitHub
- [ ] `DEBUG` is off (it is, with `storefront.settings.prod`)
- [ ] A strong password for your admin account
- [ ] `SEED_PASSWORD` is not the default
- [ ] Only fake demo data. Never store real customer data on a practice site
- [ ] The admin panel is public, so protect it with a strong password

Next: [Lesson 11: Fixing common errors](11-troubleshooting.md)
