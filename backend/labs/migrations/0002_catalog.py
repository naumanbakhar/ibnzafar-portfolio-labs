from django.db import migrations
def seed(apps,schema):
    Product=apps.get_model('labs','Product')
    for name,cat,price,img,desc in [('Studio headphones','Audio','129.00','headphones.jpg','Immersive sound with a clean, understated design.'),('Everyday transit backpack','Travel','89.00','backpack.jpg','A versatile carry for work and everyday travel.'),('Insulated steel bottle','Essentials','34.00','bottle.jpg','Reusable hydration for every routine.'),('Compact wireless speaker','Audio','79.00','speaker.jpg','Portable sound with a minimal footprint.')]:
        Product.objects.create(name=name,category=cat,price=price,image=img,description=desc)
class Migration(migrations.Migration):
    dependencies=[('labs','0001_initial')]
    operations=[migrations.RunPython(seed,migrations.RunPython.noop)]
