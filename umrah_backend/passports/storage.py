from django.conf import settings
from django.core.files.storage import FileSystemStorage


class PrivatePassportStorage(FileSystemStorage):
    def __init__(self, *args, **kwargs):
        kwargs["location"] = settings.PRIVATE_STORAGE_ROOT
        kwargs["base_url"] = None
        super().__init__(*args, **kwargs)


private_passport_storage = PrivatePassportStorage()
