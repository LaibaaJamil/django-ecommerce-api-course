from django.http import HttpResponse

from .tasks import notify_customers


def run_background_task(request):
    notify_customers.delay('Hello')
    return HttpResponse('Task was sent to the queue.')
