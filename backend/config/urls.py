from django.urls import path
from labs import views as v
urlpatterns=[path('api/session/',v.session),path('api/register/',v.register),path('api/login/',v.signin),path('api/logout/',v.signout),path('api/findings/',v.findings),path('api/findings/<int:pk>/',v.finding),path('api/alerts/',v.alerts),path('api/alerts/<int:pk>/',v.alert),path('api/products/',v.products),path('api/orders/',v.orders),path('api/transactions/',v.transactions),path('api/transactions/<int:pk>/',v.txn),path('api/bookings/',v.bookings),path('api/bookings/<int:pk>/',v.booking),path('api/export/<str:kind>/',v.export)]

# Convenience for private local demonstration of the prebuilt React bundle.
from django.conf import settings
from django.views.static import serve
from django.http import FileResponse
from pathlib import Path
FRONTEND = Path(__file__).resolve().parents[2] / 'frontend' / 'dist'
if settings.DEBUG or settings.PREVIEW_PASSWORD:
    urlpatterns += [path('',lambda req: FileResponse(open(FRONTEND/'index.html','rb'),content_type='text/html')),path('assets/<path:path>',serve,{'document_root':FRONTEND/'assets'})]

# Health check is intentionally content-free.
from django.http import HttpResponse
urlpatterns += [path('healthz/', lambda request: HttpResponse('ok', content_type='text/plain'))]
