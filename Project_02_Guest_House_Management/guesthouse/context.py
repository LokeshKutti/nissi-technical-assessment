from django.conf import settings


def guest_house(request):
    """Makes the guest house details available in every template."""
    return {'house': settings.GUEST_HOUSE}
