from django.conf import settings

def settings_constants(request):

    context = {
        'admin_name': settings.ADMIN_NAME,
        'admin_email': settings.ADMIN_EMAIL,
        '30th_anniversary': settings.ANNIVERSARY_30,
        'drawpile_enabled': settings.DRAWPILE_ENABLED,
        'sketcher_enabled': settings.SKETCHER_ENABLED,
        'min_pictures_for_sketcher': settings.MIN_PICTURES_FOR_SKETCHER,
    }
    return context
