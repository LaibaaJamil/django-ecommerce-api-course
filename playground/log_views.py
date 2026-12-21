import logging

from django.http import HttpResponse

logger = logging.getLogger(__name__)


def log_demo(request):
    logger.debug('This is a debug message (hidden when the level is INFO)')
    logger.info('Someone opened the log demo page')
    logger.warning('This is a warning')
    try:
        1 / 0
    except ZeroDivisionError:
        logger.error('Something went wrong', exc_info=True)  # exc_info=True also writes the full error details
    return HttpResponse('Done. Look at the PowerShell window and at the file general.log')
