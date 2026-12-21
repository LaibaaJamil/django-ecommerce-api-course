from django.core.exceptions import ValidationError

MAX_FILE_SIZE_KB = 50


def validate_file_size(file):
    if file.size > MAX_FILE_SIZE_KB * 1024:
        raise ValidationError(f'Files cannot be larger than {MAX_FILE_SIZE_KB}KB!')
