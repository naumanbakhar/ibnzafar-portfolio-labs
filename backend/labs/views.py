import csv,json,random,re
from datetime import datetime,time,timedelta
from decimal import Decimal
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError
from django.http import JsonResponse,HttpResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_protect,ensure_csrf_cookie
from django.views.decorators.http import require_POST,require_GET
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import *
from .serializers import *
from .seed import seed_user
User=get_user_model()
def body(req):
    try:
        data=json.loads(req.body)
        return data if isinstance(data,dict) else {}
    except (ValueError,TypeError): return {}
@ensure_csrf_cookie
@require_GET
def session(req):
    return JsonResponse({'user':req.user.username if req.user.is_authenticated else None})
@require_POST
@csrf_protect
def register(req):
    data=body(req); name=data.get('username',''); password=data.get('password','')
    if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9_.-]{3,40}',name) or not isinstance(password,str) or len(password)>128:
        return JsonResponse({'error':'Use a 3–40 character username and valid password.'},status=400)
    try:
        with transaction.atomic():
            user=User(username=name); validate_password(password,user); user.set_password(password); user.save(); seed_user(user)
    except ValidationError as e: return JsonResponse({'error':' '.join(e.messages)},status=400)
    except IntegrityError: return JsonResponse({'error':'Username unavailable.'},status=400)
    login(req,user); return JsonResponse({'user':name},status=201)
@require_POST
@csrf_protect
def signin(req):
    data=body(req); name=data.get('username',''); password=data.get('password','')
    if not isinstance(name,str) or not isinstance(password,str) or len(name)>150 or len(password)>128: return JsonResponse({'error':'Invalid credentials.'},status=400)
    user=authenticate(req,username=name,password=password)
    if not user: return JsonResponse({'error':'Invalid credentials.'},status=401)
    login(req,user); return JsonResponse({'user':user.username})
@require_POST
@csrf_protect
def signout(req):
    logout(req); return JsonResponse({'user':None})
def owned(model,req): return model.objects.filter(owner=req.user).order_by('-created','-id')
@api_view(['GET'])
def findings(req): return Response(FindingSerializer(owned(Finding,req),many=True).data)
@api_view(['PATCH'])
def finding(req,pk):
    obj=get_object_or_404(owned(Finding,req),pk=pk); s=FindingSerializer(obj,data=req.data,partial=True); s.is_valid(raise_exception=True); s.save(); return Response(s.data)
@api_view(['GET','POST'])
def alerts(req):
    if req.method=='POST':
        title,sev,src=random.choice([('Sample anomalous sign-in','High','Demo identity sensor'),('Sample firewall policy change','Medium','Demo firewall'),('Sample scheduled health check','Low','Demo agent')])
        return Response(AlertSerializer(Alert.objects.create(owner=req.user,title=title,severity=sev,source=src)).data,status=201)
    return Response(AlertSerializer(owned(Alert,req),many=True).data)
@api_view(['PATCH'])
def alert(req,pk):
    obj=get_object_or_404(owned(Alert,req),pk=pk); s=AlertSerializer(obj,data=req.data,partial=True); s.is_valid(raise_exception=True); s.save(); return Response(s.data)
@api_view(['GET'])
def products(req): return Response(ProductSerializer(Product.objects.all().order_by('id'),many=True).data)
@api_view(['GET','POST'])
def orders(req):
    if req.method=='GET': return Response(OrderSerializer(owned(Order,req).prefetch_related('items__product'),many=True).data)
    items=req.data.get('items') if isinstance(req.data,dict) else None
    if not isinstance(items,list) or not 1<=len(items)<=20: return Response({'error':'Add 1–20 products.'},status=400)
    with transaction.atomic():
        lines=[]; seen=set(); total=Decimal('0')
        for line in items:
            if not isinstance(line,dict): return Response({'error':'Invalid item.'},status=400)
            pid=line.get('product'); qty=line.get('quantity')
            if type(pid)!=int or type(qty)!=int or not 1<=qty<=20 or pid in seen: return Response({'error':'Invalid quantity or duplicate product.'},status=400)
            p=get_object_or_404(Product,pk=pid); seen.add(pid); total+=p.price*qty; lines.append((p,qty))
        order=Order.objects.create(owner=req.user,total=total)
        OrderItem.objects.bulk_create([OrderItem(order=order,product=p,quantity=q,unit_price=p.price) for p,q in lines])
    return Response(OrderSerializer(order).data,status=201)
@api_view(['GET','POST'])
def transactions(req):
    if req.method=='GET': return Response(TransactionSerializer(owned(Transaction,req).order_by('-date','-id'),many=True).data)
    s=TransactionSerializer(data=req.data); s.is_valid(raise_exception=True); s.save(owner=req.user); return Response(s.data,status=201)
@api_view(['PATCH','DELETE'])
def txn(req,pk):
    obj=get_object_or_404(owned(Transaction,req),pk=pk)
    if req.method=='DELETE': obj.delete(); return Response(status=204)
    s=TransactionSerializer(obj,data=req.data,partial=True); s.is_valid(raise_exception=True); s.save(); return Response(s.data)
SERVICES={'Strategy consultation':30,'Technical discovery':45,'Security review':60}
@api_view(['GET','POST'])
def bookings(req):
    if req.method=='GET': return Response(BookingSerializer(owned(Booking,req).order_by('date','start'),many=True).data)
    s=BookingSerializer(data=req.data); s.is_valid(raise_exception=True); v=s.validated_data
    service=v['service']; day=v['date']; start=v['start']
    if service not in SERVICES or not timezone.localdate()<=day<=timezone.localdate()+timedelta(days=90) or start.minute not in (0,30) or start.second or start.microsecond:
        return Response({'error':'Select an available service, date and half-hour slot.'},status=400)
    end=(datetime.combine(day,start)+timedelta(minutes=SERVICES[service])).time()
    if not time(9)<=start<time(17) or not start<end<=time(17) or datetime.combine(day,start)<=timezone.localtime().replace(tzinfo=None):
        return Response({'error':'Choose a future slot within 9 AM–5 PM.'},status=400)
    try:
        with transaction.atomic():
            User.objects.select_for_update().get(pk=req.user.pk)
            if Booking.objects.filter(owner=req.user,date=day,status='Confirmed',start__lt=end,end__gt=start).exists(): return Response({'error':'This time overlaps another confirmed booking.'},status=409)
            booking=s.save(owner=req.user,end=end)
    except IntegrityError: return Response({'error':'Slot already booked.'},status=409)
    return Response(BookingSerializer(booking).data,status=201)
@api_view(['PATCH'])
def booking(req,pk):
    obj=get_object_or_404(owned(Booking,req),pk=pk)
    if req.data.get('status')!='Cancelled': return Response({'error':'Only cancellation is supported.'},status=400)
    obj.status='Cancelled';obj.save(update_fields=['status']);return Response(BookingSerializer(obj).data)
def safe(v):
    s=str(v); return "'"+s if s.lstrip().startswith(('=','+','-','@')) else s
@api_view(['GET'])
def export(req,kind):
    registry={'findings':(Finding,['title','severity','asset','status','notes']),'alerts':(Alert,['title','severity','source','status','created']),'transactions':(Transaction,['name','kind','amount','date','status']),'bookings':(Booking,['service','date','start','end','status'])}
    if kind not in registry: return Response(status=404)
    model,fields=registry[kind]; res=HttpResponse(content_type='text/csv');res['Content-Disposition']=f'attachment; filename="ibnzafar-{kind}.csv"'
    writer=csv.writer(res);writer.writerow(fields)
    for obj in owned(model,req):writer.writerow([safe(getattr(obj,f)) for f in fields])
    return res
