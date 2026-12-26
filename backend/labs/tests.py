from django.test import TestCase, Client
from django.utils import timezone
from datetime import timedelta
from .models import *
class LabTests(TestCase):
    def setUp(self):
        self.client=Client(enforce_csrf_checks=True)
        self.client.get('/api/session/')
        self.post('/api/register/',{'username':'demo_tester','password':'PurpleGarden!8471'},201)
    def request(self,path,method='GET',data=None,status=200,client=None):
        c=client or self.client
        kwargs={} if method=='GET' else {'data':data or {},'content_type':'application/json','HTTP_X_CSRFTOKEN':c.cookies['csrftoken'].value}
        r=getattr(c,method.lower())(path,**kwargs);self.assertEqual(r.status_code,status,r.content);return r.json() if r.get('Content-Type','').startswith('application/json') else r
    def post(self,path,data,status=200): return self.request(path,'POST',data,status)
    def patch(self,path,data,status=200): return self.request(path,'PATCH',data,status)
    def test_security_and_auth(self):
        anon=Client(enforce_csrf_checks=True)
        self.request('/api/findings/',status=403,client=anon)
        self.assertEqual(anon.post('/api/login/',{'username':'demo_tester','password':'PurpleGarden!8471'}).status_code,403)
        self.assertEqual(self.client.post('/api/alerts/',{},content_type='application/json').status_code,403)
        self.post('/api/logout/',{})
        self.request('/api/findings/',status=403)
        self.post('/api/login/',{'username':'demo_tester','password':'wrong'},401)
        self.post('/api/login/',{'username':'demo_tester','password':'PurpleGarden!8471'})
        self.assertEqual(len(self.request('/api/findings/')),6)
    def test_findings_and_isolation(self):
        f=self.request('/api/findings/')[0]
        self.patch(f'/api/findings/{f["id"]}/',{'status':'Resolved','notes':'Reviewed'})
        self.assertEqual(Finding.objects.get(id=f['id']).notes,'Reviewed')
        self.patch(f'/api/findings/{f["id"]}/',{'status':'Impossible'},400)
        other=Client(enforce_csrf_checks=True);other.get('/api/session/')
        self.request('/api/register/','POST',{'username':'other_user','password':'OrangeGarden!1572'},201,other)
        self.assertNotIn(f['id'],[x['id'] for x in self.request('/api/findings/',client=other)])
        self.request(f'/api/findings/{f["id"]}/','PATCH',{'status':'Resolved'},404,other)
        self.assertIn(b'Reviewed',self.client.get('/api/export/findings/').content)
    def test_alert_workflow(self):
        alert=self.post('/api/alerts/',{},201)
        self.patch(f'/api/alerts/{alert["id"]}/',{'status':'Escalated'})
        self.assertEqual(Alert.objects.get(id=alert['id']).status,'Escalated')
        self.assertEqual(len(self.request('/api/alerts/')),5)
    def test_commerce(self):
        p=self.request('/api/products/')[0]
        order=self.post('/api/orders/',{'items':[{'product':p['id'],'quantity':2,'unit_price':'0.01'}]},201)
        self.assertEqual(Decimal(order['total']),Decimal(p['price'])*2)
        self.post('/api/orders/',{'items':[{'product':p['id'],'quantity':0}]},400)
        self.assertEqual(len(self.request('/api/orders/')),1)
    def test_transaction(self):
        t=self.post('/api/transactions/',{'name':'=test','kind':'Income','amount':'25.50','date':str(timezone.localdate()),'status':'Pending'},201)
        self.patch(f'/api/transactions/{t["id"]}/',{'status':'Paid'})
        self.assertEqual(Transaction.objects.get(pk=t['id']).status,'Paid')
        self.assertIn(b"'=test",self.client.get('/api/export/transactions/').content)
        self.post('/api/transactions/',{'name':'Bad','kind':'Income','amount':'-1','date':str(timezone.localdate())},400)
        self.request(f'/api/transactions/{t["id"]}/','DELETE',status=204)
    def test_booking_conflicts(self):
        day=str(timezone.localdate()+timedelta(days=1))
        b=self.post('/api/bookings/',{'service':'Security review','date':day,'start':'10:00'},201)
        self.assertEqual(b['end'],'11:00:00')
        self.post('/api/bookings/',{'service':'Strategy consultation','date':day,'start':'10:30'},409)
        self.post('/api/bookings/',{'service':'Security review','date':day,'start':'16:30'},400)
        self.patch(f'/api/bookings/{b["id"]}/',{'status':'Cancelled'})
        self.post('/api/bookings/',{'service':'Strategy consultation','date':day,'start':'10:30'},201)
