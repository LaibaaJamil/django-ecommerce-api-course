from django.conf import settings
from django.core.mail import EmailMessage, mail_admins, send_mail
from django.http import HttpResponse
from templated_mail.mail import BaseEmailMessage


def send_simple_email(request):
    # Lecture: Sending Emails
    try:
        send_mail('subject', 'message', 'info@storefront.example', ['bob@storefront.example'])
        mail_admins('subject', 'message', html_message='<b>message</b>')
    except ValueError:  # BadHeaderError is a kind of ValueError
        return HttpResponse('Invalid header.', status=400)
    return HttpResponse('Emails sent. Look at the terminal where runserver is running.')


def send_email_with_attachment(request):
    # Lecture: Attaching Files
    try:
        message = EmailMessage(
            'subject', 'message', 'from@storefront.example', ['john@storefront.example'])
        message.attach_file(str(settings.BASE_DIR / 'playground' / 'static' / 'images' / 'sample.jpg'))
        message.send()
    except ValueError:
        return HttpResponse('Invalid header.', status=400)
    return HttpResponse('Email with attachment sent.')


def send_templated_email(request):
    # Lecture: Sending Templated Emails
    try:
        message = BaseEmailMessage(
            template_name='emails/hello.html',
            context={'name': 'Student'})
        message.send(['john@storefront.example'])
    except ValueError:
        return HttpResponse('Invalid header.', status=400)
    return HttpResponse('Templated email sent.')

