from .models import *
from django.utils import timezone
from datetime import timedelta
def seed_user(user):
    for title,sev,asset,desc,rec in [
        ('Insecure session configuration','High','Customer portal','Session security settings need review.','Enable secure cookies, rotate sessions and test expiry.'),
        ('Missing multi-factor authentication','High','Admin portal','Privileged accounts lack a second factor.','Enforce MFA and provide recovery procedures.'),
        ('Dependency review required','Medium','Web application','Sample dependencies require maintenance review.','Inventory and update dependencies after testing.'),
        ('Incomplete security headers','Medium','Public website','Browser security policy needs hardening.','Apply appropriate CSP and frame restrictions.'),
        ('Verbose error messages','Low','API gateway','Error responses expose unnecessary details.','Return generic client errors and log diagnostics privately.'),
        ('Excessive administrative privileges','Critical','Internal dashboard','Illustrative access control finding.','Review role assignments and implement least privilege.')]:
        Finding.objects.create(owner=user,title=title,severity=sev,asset=asset,description=desc,recommendation=rec)
    for title,sev,src in [('Repeated sign-in failures','High','Identity gateway'),('Unusual outbound volume','Medium','Network telemetry'),('Endpoint policy change','Medium','Endpoint sensor'),('Scheduled integrity check','Low','System agent')]:
        Alert.objects.create(owner=user,title=title,severity=sev,source=src)
    for name,kind,amount,offset,status in [('Website milestone','Income','2400',0,'Paid'),('Cloud hosting','Expense','160',2,'Paid'),('Security assessment','Income','1250',4,'Pending'),('Software licenses','Expense','220',7,'Paid'),('Integration project','Income','1850',18,'Paid')]:
        Transaction.objects.create(owner=user,name=name,kind=kind,amount=amount,date=timezone.localdate()-timedelta(days=offset),status=status)
