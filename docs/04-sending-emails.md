# Lesson 4: Sending emails

## What you will learn
Plain emails, emails to the site admins, emails with an **attachment**, and emails built from an **HTML template**.

## No mail server needed
By default Django **prints** every email in the terminal where `runserver` is running
(`EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'` in `storefront/settings/common.py`).
So you can test safely without sending real emails to anyone.

## The demo pages (code: `playground/email_views.py`)
Keep the website running, open each page, then **look at the terminal**:

| Page | What it shows |
|---|---|
| <http://127.0.0.1:8000/playground/email/simple/> | `send_mail(...)` and `mail_admins(...)`. The admin email gets `[Django]` in front of its subject. |
| <http://127.0.0.1:8000/playground/email/attachment/> | `EmailMessage` with a picture attached (you see it as a block of letters) |
| <http://127.0.0.1:8000/playground/email/template/> | An HTML email built from `playground/templates/emails/hello.html` |

Open `playground/email_views.py` and read the three functions. Each is only a few lines.

## Optional: a fake mail server with a nice screen (smtp4dev)
A tool like **smtp4dev** catches your emails and shows them in a web page, like a fake inbox.
Install it from <https://github.com/rnwood/smtp4dev> (follow its README), start it, then set these before `runserver`:

```powershell
$env:EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
$env:EMAIL_PORT = "2525"
```
(`EMAIL_HOST` is already `localhost`. Use the SMTP port your smtp4dev shows.) Open the pages above again and
the emails appear in the smtp4dev screen. To go back to the terminal output, close the terminal window and open a new one.

## Real emails (for later)
A real site needs an email service (SMTP). You set `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`
as environment variables. **Never** write those passwords in the code.

Next: [Lesson 5: Background tasks](05-background-tasks.md)
