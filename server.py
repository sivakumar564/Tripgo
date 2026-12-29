import json, sqlite3, hashlib, hmac, secrets, os, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
from pathlib import Path
ROOT=Path(__file__).resolve().parent; DB=ROOT/'tripgo.db'; PORT=int(os.environ.get('PORT','8000')); TOKENS={}
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
 c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT,email TEXT UNIQUE,phone TEXT,salt TEXT,password TEXT,role TEXT DEFAULT 'user'); CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY,user_id INTEGER,kind TEXT,item TEXT,details TEXT,price INTEGER,status TEXT DEFAULT 'Confirmed',created TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS trips(id INTEGER PRIMARY KEY,user_id INTEGER,title TEXT,destination TEXT,start_date TEXT,end_date TEXT,travellers INTEGER,budget INTEGER,notes TEXT); CREATE TABLE IF NOT EXISTS checks(id INTEGER PRIMARY KEY,user_id INTEGER,trip_key TEXT,item TEXT,done INTEGER DEFAULT 0);'''); return c
def ph(p,s): return hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),150000).hex()
DEST=[
(1,'Ooty','Tamil Nadu','Hill station',6500,3,'October to June','Tea gardens, mountain views and the Nilgiri Mountain Railway.','Botanical Garden • Ooty Lake • Doddabetta Peak',11.4064,76.6932,'https://images.unsplash.com/photo-1593693397690-362cb9666fc2?w=900'),
(2,'Kodaikanal','Tamil Nadu','Hill station',5500,3,'October to June','A peaceful hill town with a star-shaped lake and forest trails.','Kodaikanal Lake • Coaker’s Walk • Pillar Rocks',10.2381,77.4892,'https://images.unsplash.com/photo-1606293926075-69a00db2c3c8?w=900'),
(3,'Yercaud','Tamil Nadu','Hill station',4000,2,'October to June','A relaxed hill retreat surrounded by coffee plantations.','Yercaud Lake • Lady’s Seat • Pagoda Point',11.7753,78.209,'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=900'),
(4,'Mahabalipuram','Tamil Nadu','Heritage',3500,2,'November to February','A coastal heritage town famous for Pallava rock-cut temples.','Shore Temple • Five Rathas • Arjuna’s Penance',12.6269,80.1927,'https://images.unsplash.com/photo-1566296314736-6eaac1ca0cb9?w=900'),
(5,'Puducherry','Puducherry','Beach & culture',6000,3,'October to March','French-colonial streets, cafes and calm beaches.','White Town • Promenade • Auroville • Paradise Beach',11.9416,79.8083,'https://images.unsplash.com/photo-1582510003544-4d00b7f74220?w=900'),
(6,'Munnar','Kerala','Nature',8500,3,'September to March','Rolling tea estates, waterfalls and scenic mountain roads.','Eravikulam • Mattupetty Dam • Tea Museum',10.0889,77.0595,'https://images.unsplash.com/photo-1500534623283-312aade485b7?w=900'),
(7,'Coorg','Karnataka','Nature',9000,3,'October to March','Coffee estates, waterfalls and forested hills.','Abbey Falls • Raja’s Seat • Dubare',12.3375,75.8069,'https://images.unsplash.com/photo-1511497584788-876760111969?w=900'),
(8,'Goa','Goa','Beach',11000,4,'November to February','A lively coast with beaches, heritage, markets and water activities.','Calangute • Baga • Old Goa • Fontainhas',15.2993,74.124,'https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=900'),
(9,'Jaipur','Rajasthan','Heritage',10000,3,'October to March','The Pink City is known for forts, palaces and colourful bazaars.','Amber Fort • Hawa Mahal • City Palace',26.9124,75.7873,'https://images.unsplash.com/photo-1477587458883-47145ed94245?w=900'),
(10,'Manali','Himachal Pradesh','Adventure',12000,4,'October to June','A mountain destination for scenic valleys and adventure activities.','Solang Valley • Old Manali • Hadimba Temple',32.2396,77.1887,'https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=900')]
HOTELS=[]
for d in DEST:
 for j,k in enumerate(['Budget','Comfort','Premium']): HOTELS.append({'id':d[0]*10+j,'destination':d[1],'name':f'{d[1]} {k} Stay','category':k,'price':1800+j*1400+d[0]*90,'rating':4.1+j*.2,'facilities':'Wi-Fi • Breakfast • Parking • 24-hour reception','description':'Comfortable sample accommodation close to popular local attractions.'})
GUIDES=[{'id':1,'name':'Arun Kumar','place':'Ooty','languages':'Tamil, English','speciality':'Nature and local history','experience':'5 years','fee':1200},{'id':2,'name':'Meera S','place':'Puducherry','languages':'Tamil, English, French','speciality':'Heritage and food walks','experience':'4 years','fee':1500},{'id':3,'name':'Rahul N','place':'Jaipur','languages':'Hindi, English','speciality':'Forts and culture','experience':'7 years','fee':1800},{'id':4,'name':'Anjali P','place':'Munnar','languages':'Malayalam, Tamil, English','speciality':'Tea estates and nature','experience':'3 years','fee':1300}]
def init():
 c=db()
 for name,email,pw,role in [('TripGo Demo','demo@tripgo.test','Demo@1234','user'),('TripGo Admin','admin@tripgo.test','Admin@1234','admin')]:
  if not c.execute('SELECT id FROM users WHERE email=?',(email,)).fetchone():
   s=secrets.token_hex(16); c.execute('INSERT INTO users(name,email,salt,password,role) VALUES(?,?,?,?,?)',(name,email,s,ph(pw,s),role))
 c.commit(); c.close()
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT/'static'),**kw)
 def log_message(self,*a): pass
 def out(self,x,status=200):
  b=json.dumps(x).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
 def body(self): return json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))) or b'{}')
 def uid(self): return TOKENS.get(self.headers.get('Authorization','').replace('Bearer ',''))
 def do_GET(self):
  p=urlparse(self.path).path; u=self.uid()
  if p=='/api/destinations': return self.out([dict(id=x[0],name=x[1],state=x[2],category=x[3],budget=x[4],days=x[5],best=x[6],description=x[7],highlights=x[8],lat=x[9],lon=x[10],image=x[11]) for x in DEST])
  if p=='/api/hotels': return self.out(HOTELS)
  if p=='/api/guides': return self.out(GUIDES)
  if p=='/api/emergency': return self.out({'notice':'Demo directory. Verify nearby facilities and contact details locally.','services':[{'name':'Government Hospital','place':x[1],'type':'Hospital','phone':'Verify locally'} for x in DEST]})
  if p=='/api/me':
   if not u:return self.out({'error':'Login required'},401)
   c=db(); r=c.execute('SELECT id,name,email,phone,role FROM users WHERE id=?',(u,)).fetchone(); c.close(); return self.out(dict(r))
  if p in ['/api/bookings','/api/trips']:
   if not u:return self.out({'error':'Login required'},401)
   c=db(); rows=c.execute('SELECT * FROM '+('bookings' if p.endswith('bookings') else 'trips')+' WHERE user_id=? ORDER BY id DESC',(u,)).fetchall(); c.close(); return self.out([dict(r) for r in rows])
  if p=='/api/admin':
   if not u:return self.out({'error':'Login required'},401)
   c=db(); r=c.execute('SELECT role FROM users WHERE id=?',(u,)).fetchone();
   if not r or r[0]!='admin':c.close();return self.out({'error':'Admin only'},403)
   x={'users':c.execute('SELECT COUNT(*) FROM users').fetchone()[0],'bookings':c.execute('SELECT COUNT(*) FROM bookings').fetchone()[0],'trips':c.execute('SELECT COUNT(*) FROM trips').fetchone()[0]};c.close();return self.out(x)
  return super().do_GET()
 def do_POST(self):
  p=urlparse(self.path).path; d=self.body()
  if p in ['/api/register','/api/login']:
   c=db()
   if p.endswith('register'):
    name=d.get('name','').strip();email=d.get('email','').lower().strip();pw=d.get('password','')
    if not name or '@' not in email or len(pw)<8:c.close();return self.out({'error':'Enter a name, valid email and password of at least 8 characters.'},400)
    s=secrets.token_hex(16)
    try:cur=c.execute('INSERT INTO users(name,email,phone,salt,password) VALUES(?,?,?,?,?)',(name,email,d.get('phone',''),s,ph(pw,s)));c.commit();uid=cur.lastrowid
    except sqlite3.IntegrityError:c.close();return self.out({'error':'Email already registered.'},409)
   else:
    r=c.execute('SELECT * FROM users WHERE email=?',(d.get('email','').lower(),)).fetchone()
    if not r or not hmac.compare_digest(ph(d.get('password',''),r['salt']),r['password']):c.close();return self.out({'error':'Incorrect email or password.'},401)
    uid=r['id'];name=r['name'];email=r['email']
   c.close();token=secrets.token_urlsafe(32);TOKENS[token]=uid;return self.out({'token':token,'user':{'id':uid,'name':name,'email':email}})
  u=self.uid()
  if not u:return self.out({'error':'Please log in first.'},401)
  c=db()
  if p=='/api/bookings':
   cur=c.execute('INSERT INTO bookings(user_id,kind,item,details,price) VALUES(?,?,?,?,?)',(u,d.get('kind','Hotel'),d.get('item','TripGo booking'),json.dumps(d.get('details',{})),int(d.get('price',0))));c.commit();x={'id':cur.lastrowid,'status':'Confirmed'};c.close();return self.out(x,201)
  if p=='/api/trips':
   cur=c.execute('INSERT INTO trips(user_id,title,destination,start_date,end_date,travellers,budget,notes) VALUES(?,?,?,?,?,?,?,?)',(u,d.get('title','My trip'),d.get('destination',''),d.get('start_date',''),d.get('end_date',''),int(d.get('travellers',1)),int(d.get('budget',0)),d.get('notes','')));c.commit();x={'id':cur.lastrowid};c.close();return self.out(x,201)
  c.close();return self.out({'error':'Not found'},404)
 def do_DELETE(self):
  u=self.uid();p=urlparse(self.path).path
  if not u:return self.out({'error':'Login required'},401)
  if p.startswith('/api/bookings/'):
   c=db();c.execute("UPDATE bookings SET status='Cancelled' WHERE id=? AND user_id=?",(int(p.rsplit('/',1)[1]),u));c.commit();c.close();return self.out({'ok':True})
  return self.out({'error':'Not found'},404)
if __name__=='__main__':
 init();print(f'TripGo is ready: http://localhost:{PORT}');ThreadingHTTPServer(('127.0.0.1',PORT),H).serve_forever()
