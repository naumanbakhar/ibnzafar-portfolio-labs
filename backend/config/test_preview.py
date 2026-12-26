import base64
from django.test import SimpleTestCase, override_settings
from django.http import HttpResponse
from django.test import RequestFactory
from config.preview import PrivatePreviewMiddleware

@override_settings(PREVIEW_USERNAME='owner', PREVIEW_PASSWORD='test-only-example-long-password')
class PreviewGateTests(SimpleTestCase):
    def test_private_routes(self):
        factory = RequestFactory()
        middleware = PrivatePreviewMiddleware(lambda request: HttpResponse('passed'))
        for path in ('/', '/assets/logo.png', '/api/session/', '/api/findings/'):
            self.assertEqual(middleware(factory.get(path)).status_code, 401)
            self.assertEqual(middleware(factory.get(path, HTTP_AUTHORIZATION='Basic invalid')).status_code, 401)
            token = base64.b64encode(b'owner:test-only-example-long-password').decode()
            response = middleware(factory.get(path, HTTP_AUTHORIZATION='Basic ' + token))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response['Cache-Control'], 'private, no-store')
        self.assertEqual(middleware(factory.get('/healthz/')).status_code, 200)
