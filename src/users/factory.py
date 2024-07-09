from app.testing import register
from django.contrib.auth.models import AnonymousUser


@register
def user(self, **kwargs):
    return self.mixer.blend("users.User", **kwargs)


@register
def anon(self, **kwargs):
    return AnonymousUser()
