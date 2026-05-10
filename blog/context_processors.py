from django.conf import settings

from .models import Category


def site_info(request):
    return {
        'SITE_NAME': getattr(settings, 'SITE_NAME', 'Django Blog'),
        'SITE_TITLE': getattr(settings, 'SITE_TITLE', 'Django Blog - 技术博客'),
        'ICP_INFO': getattr(settings, 'ICP_INFO', ''),
        'GOV_INFO': getattr(settings, 'GOV_INFO', '')
    }


def categories(request):
    return {
        'categories': Category.objects.all()
    }
