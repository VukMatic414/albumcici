from flask import Flask, request, jsonify, send_from_directory
from pathlib import Path
import json, uuid, re
from PIL import Image
app=Flask(__name__, static_folder=None)
app.config['MAX_CONTENT_LENGTH']=420*1024*1024
ROOT=Path(__file__).resolve().parent
ORDERS=ROOT/'private_orders'
@app.get('/')
def home(): return send_from_directory(ROOT,'index.html')
@app.post('/api/orders')
def order():
    try:
        d=json.loads(request.form['order']); c=d['customer']; albums=d['albums']; assert 0<len(albums)<=10
        assert all(isinstance(c[k],str) and c[k].strip() for k in ['name','phone','email','street','city','zip']); assert re.fullmatch(r'\d{5}',c['zip'])
        prices=[(10,10,3190),(12,14,3290),(16,20,3390)]; total=0; uploads=[]
        for i,a in enumerate(albums):
            assert type(a['pack']) is int and 0<=a['pack']<3
            lo,hi,price=prices[a['pack']]; assert lo<=len(a['photos'])<=hi; total+=price
            for j in range(len(a['photos'])):
                f=request.files[f'photo_{i}_{j}']; im=Image.open(f.stream); assert im.format in ('JPEG','PNG','WEBP'); ext={'JPEG':'jpg','PNG':'png','WEBP':'webp'}[im.format]; im.verify(); f.stream.seek(0,2); assert f.stream.tell()<=20*1024*1024; f.stream.seek(0); uploads.append((f,f'{i}_{j}.{ext}'))
        ident=uuid.uuid4().hex; folder=ORDERS/ident; folder.mkdir(parents=True); d['total_rsd']=total
        for f,name in uploads: f.save(folder/name)
        (folder/'order.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8'); return jsonify(id=ident)
    except Exception: return jsonify(error='Neispravna narudžbina'),400
if __name__=='__main__': app.run(port=8000)
