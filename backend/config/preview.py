"""Server-side gate: protect every portfolio page, asset and API."""
import base64
import binascii
import hmac
from django.conf import settings
from django.http import HttpResponse

class PrivatePreviewMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == '/healthz/':
            return self.get_response(request)
        header = request.headers.get('Authorization', '')
        valid = False
        if header.startswith('Basic '):
            try:
                raw = base64.b64decode(header[6:], validate=True)
                user, separator, password = raw.partition(b':')
                valid = bool(separator) and hmac.compare_digest(user, settings.PREVIEW_USERNAME.encode()) & hmac.compare_digest(password, settings.PREVIEW_PASSWORD.encode())
            except (ValueError, binascii.Error):
                pass
        if not valid:
            response = HttpResponse('Private Ibnzafar preview. Sign in with the owner-issued preview credentials.', status=401, content_type='text/plain')
            response['WWW-Authenticate'] = 'Basic realm="Ibnzafar private preview", charset="UTF-8"'
        else:
            response = self.get_response(request)
        response['Cache-Control'] = 'private, no-store'
        response['X-Robots-Tag'] = 'noindex, nofollow, noarchive'
        return response
