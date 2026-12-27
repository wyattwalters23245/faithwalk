import importlib.util, pathlib, os
from datetime import datetime
root = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("faithwalk_app", root / "app.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
app = mod.app
entry = dict(entry_id=1,title="<test>",content="Line one\nLine two <script>",created_at=datetime(2026,10,20,9,30),category_id=1,category_name="Prayer")
categories=[dict(category_id=1,category_name="Prayer")]
from flask import render_template
for template, values in [
 ("index.html",dict(verse=dict(verse_text="Test text",reference="Test reference",devotional="Test devotional"))),
 ("index.html",dict(verse=None)),
 ("journal.html",dict(entries=[entry],categories=categories)),
 ("journal.html",dict(entries=[],categories=[])),
 ("edit_journal.html",dict(entry=entry,categories=categories)),
 ("history.html",dict(entries=[entry],categories=categories,total_entries=1,category_counts={"Prayer":1},start_date="",end_date="",selected_category="1")),
 ("history.html",dict(entries=[],categories=[],total_entries=0,category_counts={},start_date="",end_date="",selected_category=""))
]:
 with app.test_request_context("/"):
  html=render_template(template,**values)
  assert 'name="viewport"' in html
  assert "<script>" not in html
  assert "<test>" not in html
 print("PASS template",template, "populated" if values.get("entries") or values.get("verse") else "empty/editor")
print("Routes:", sorted(str(r) + " " + ",".join(sorted(r.methods - {"HEAD","OPTIONS"})) for r in app.url_map.iter_rules()))
if not os.environ.get("FAITHWALK_DB_PASSWORD"):
 print("LIVE DATABASE CHECKS BLOCKED: FAITHWALK_DB_PASSWORD is not available in this process.")
 raise SystemExit(0)
conn=mod.get_db_connection()
class BorrowedConnection:
 def __enter__(self): return conn
 def __exit__(self,*args): return False
mod.get_db_connection=lambda: BorrowedConnection()
client=app.test_client()
try:
 for path in ["/","/journal","/history","/history?start_date=2020-01-01&end_date=2099-12-31"]:
  response=client.get(path)
  assert response.status_code==200,(path,response.status_code)
  print("PASS database GET",path)
 with conn.cursor() as cur:
  cur.execute("SELECT category_id FROM categories ORDER BY category_id LIMIT 1")
  category=cur.fetchone()
 if not category:
  print("CRUD checks blocked: no categories exist.")
 else:
  data=dict(title="FaithWalk frontend verification",content="Temporary transaction-scoped verification",category_id=str(category["category_id"]))
  assert client.post("/journal/add",data=data).status_code==302
  with conn.cursor() as cur:
   cur.execute("SELECT entry_id FROM journal_entries WHERE title = %s ORDER BY entry_id DESC LIMIT 1",(data["title"],))
   eid=cur.fetchone()["entry_id"]
  assert client.get(f"/journal/edit/{eid}").status_code==200
  data["title"]="FaithWalk updated verification"
  assert client.post(f"/journal/update/{eid}",data=data).status_code==302
  with conn.cursor() as cur:
   cur.execute("SELECT count(*) AS n FROM journal_edit_history WHERE entry_id=%s",(eid,))
   assert cur.fetchone()["n"]==1
  assert client.get("/history?category_id="+data["category_id"]).status_code==200
  assert client.post(f"/journal/delete/{eid}").status_code==302
  with conn.cursor() as cur:
   cur.execute("SELECT count(*) AS n FROM journal_entries WHERE entry_id=%s",(eid,))
   assert cur.fetchone()["n"]==0
  print("PASS transaction-scoped create, edit, edit history, category filter, delete")
  with conn.cursor() as cur:
   cur.execute('SELECT verse_id, reference FROM bible_verses ORDER BY rotation_order NULLS LAST, verse_id LIMIT 1')
   verse=cur.fetchone()
   cur.execute("SELECT indexname FROM pg_indexes WHERE tablename = 'journal_entries'")
   indexes={row['indexname'] for row in cur.fetchall()}
   assert {'idx_journal_created_at','idx_journal_category_date'} <= indexes
  if verse:
   assert client.get('/journal?verse_id='+str(verse['verse_id'])).status_code==200
   data.update(title='Temporary scripture reflection',verse_id=str(verse['verse_id']))
   assert client.post('/journal/add',data=data).status_code==302
   with conn.cursor() as cur:
    cur.execute('SELECT entry_id, verse_id, created_at FROM journal_entries WHERE title=%s ORDER BY entry_id DESC LIMIT 1',('Reflection on '+verse['reference'],))
    reflection=cur.fetchone()
    assert reflection['verse_id']==verse['verse_id']
   eid=reflection['entry_id']
   assert client.post(f'/journal/update/{eid}',data=data).status_code==302
   with conn.cursor() as cur:
    cur.execute('SELECT verse_id, created_at FROM journal_entries WHERE entry_id=%s',(eid,))
    saved=cur.fetchone()
    assert saved['verse_id']==verse['verse_id'] and saved['created_at']==reflection['created_at']
   day=reflection['created_at'].strftime('%Y-%m-%d')
   report=client.get('/history?start_date='+day+'&end_date='+day+'&category_id='+data['category_id'])
   assert report.status_code==200 and verse['reference'].encode() in report.data
   assert client.post(f'/journal/delete/{eid}').status_code==302
   print('PASS linked reflection create/edit/filter/delete, original verse/date, preserved indexes')
finally:
 conn.rollback()
 conn.close()
 print("Verification transaction rolled back.")
