"""Single-process HTTP service with durable, encrypted conversation state."""
import os, time, json, sqlite3, threading, secrets, re, hmac
from contextlib import contextmanager
from uuid import uuid4
from dotenv import load_dotenv
from cryptography.fernet import Fernet
from flask import Flask, request, jsonify, abort
from waitress import serve
from agent import start, turn, finish, due
from tms import TMS, Failure

load_dotenv()
app=Flask(__name__)
app.config["MAX_CONTENT_LENGTH"]=8192
path=os.getenv("DB_PATH","rescue.db")
cipher=Fernet(os.environ["DATA_KEY"])
demo=TMS(os.environ["TMS_KEY"])
locks=[threading.Lock() for _ in range(257)]
sync_lock=threading.Lock()


@contextmanager
def db():
    conn=sqlite3.connect(path,timeout=15)
    try:
        with conn: yield conn
    finally: conn.close()


with db() as con:
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("""CREATE TABLE IF NOT EXISTS chats(
        id TEXT PRIMARY KEY, scope TEXT, ndr TEXT, state TEXT, updated REAL,
        active REAL, payload BLOB, UNIQUE(scope,ndr))""")


def lock(cid):
    return locks[hash(cid)%len(locks)]


def record(c, event):
    c["events"].append(dict(at=time.time(),event=event))


def message(c, who, text):
    if text:
        c["messages"].append(dict(at=time.time(),who=who,text=text))
        record(c, who+" message")


def save(c):
    payload=cipher.encrypt(json.dumps(c,ensure_ascii=False).encode())
    with db() as con:
        con.execute("""INSERT INTO chats VALUES(?,?,?,?,?,?,?)
            ON CONFLICT(id) DO UPDATE SET state=excluded.state,updated=excluded.updated,
            active=excluded.active,payload=excluded.payload""",
            (c["id"],c["scope"],c["ndr"],c["state"],time.time(),c["active"],payload))


def load(cid, evaluation=False):
    with db() as con:
        row=con.execute("SELECT scope,payload FROM chats WHERE id=?",(cid,)).fetchone()
    if not row or (row[0]=="demo")==evaluation: abort(404)
    return json.loads(cipher.decrypt(row[1]))


def create(e, client, evaluation=False):
    scope=client.tenant if evaluation else "demo"
    cid=uuid4().hex
    with sync_lock:
        with db() as con:
            row=con.execute("SELECT id FROM chats WHERE scope=? AND ndr=?",(scope,e["ndr_id"])).fetchone()
        if row: return row[0]
        c,hello=start(e)
        c.update(id=cid,scope=scope,key=client.key,created=time.time(),active=time.time())
        record(c,"Delivery failed · "+e["reason_code"])
        message(c,"agent",hello)
        save(c)
    return cid


def write(c):
    action=c["pending"]
    record(c,"Requested "+action["path"])
    save(c)
    try:
        result=TMS(c["key"]).write(c["awb"],action)
    except Failure as err:
        record(c,str(err))
        if "rejected" in str(err) and action["kind"]!="opt_out":
            c["state"]="human"
        save(c)
        raise
    record(c,"TMS · "+str(result.get("status",action["path"])))
    reply=finish(c)
    c["ended"]=time.time()
    message(c,"agent",reply)
    save(c)
    return reply


def process(cid,text,evaluation=False):
    with lock(cid):
        c=load(cid,evaluation)
        if c["state"]=="writing": return write(c)
        if c["state"]=="opted_out": return None
        message(c,"customer",text)
        c["active"]=time.time()
        reply=turn(c,text,TMS(c["key"]).pin)
        if c["state"]=="writing": return write(c)
        if c["state"]=="closed": c.setdefault("ended",time.time())
        message(c,"agent",reply)
        save(c)
        return reply


def check_eval():
    if os.getenv("ENABLE_EVAL")!="1": abort(404)


def field(k,maximum=1000):
    data=request.get_json()
    val=data.get(k) if isinstance(data,dict) else None
    if not isinstance(val,str) or not val.strip() or len(val)>maximum: abort(400)
    return val.strip()


def replies(text):
    return [{"text":text}] if text else []


@app.errorhandler(Failure)
def unavailable(err):
    return jsonify(error=str(err)),503


@app.post("/api/eval/conversations")
def begin():
    check_eval()
    awb=field("awb",80)
    key=field("tms_api_key",512)
    if not re.fullmatch(r"[\w-]+",awb) or not re.fullmatch(r"[!-~]+",key): abort(400)
    client=TMS(key)
    cid=create(client.find(awb),client,True)
    c=load(cid,True)
    return jsonify(conversation_id=cid,messages=[] if c["state"]=="opted_out" else replies(c["messages"][0]["text"]))


@app.post("/api/eval/conversations/<cid>/messages")
def respond(cid):
    check_eval()
    return jsonify(messages=replies(process(cid,field("text"),True)))


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.get("/health")
def health():
    with db() as con:
        count=con.execute("SELECT count(*) FROM chats WHERE scope='demo'").fetchone()[0]
    return jsonify(ok=True,shipments=count)


@app.get("/api/inbox")
def inbox():
    with db() as con:
        rows=con.execute("SELECT payload FROM chats WHERE scope='demo' ORDER BY updated DESC").fetchall()
    result=[]
    for row in rows:
        c=json.loads(cipher.decrypt(row[0]))
        result.append({k:c.get(k) for k in ("id","awb","reason","brand","state","lang","created","ended","outcome","city")})
    return jsonify(result)


@app.get("/api/chat/<cid>")
def view(cid):
    c=load(cid)
    # Public demo is restricted to synthetic sandbox data. Mask addresses in free text.
    for m in c["messages"]:
        if re.search(r"\d{5,}|\b(?:house|flat|plot|street|road|lane|address)\s*[:#]?\s*\d",m["text"],re.I):
            m["text"]="[Private delivery details]"
    return jsonify(messages=c["messages"],events=c["events"],state=c["state"])


@app.post("/api/chat/<cid>")
def customer(cid):
    return jsonify(messages=replies(process(cid,field("text"))))


@app.post("/api/ops/<cid>")
def ops(cid):
    if not hmac.compare_digest(request.headers.get("X-Ops-Pin","").encode(),os.environ["OPS_PIN"].encode()): abort(403)
    with lock(cid):
        c=load(cid)
        action=field("action")
        if c["state"] not in ("open","confirm","human"): abort(409)
        if action=="takeover":
            c["state"]="human"
            c.pop("pending",None)
            record(c,"Operator took over")
        elif action=="reply" and c["state"]=="human":
            text=field("text")
            if re.search("refund|discount|free delivery|छूट|தள்ளுபடி",text,re.I): abort(400)
            message(c,"operator",text)
        elif action=="release" and c["state"]=="human":
            c.update(state="open",active=time.time())
            record(c,"Automation resumed")
        else: abort(400)
        save(c)
    return jsonify(ok=True)


def poll():
    while True:
        try:
            for page in demo.pages():
                for e in page: create(e,demo)
                time.sleep(3)
        except (Failure,KeyError,ValueError):
            print("Sync delayed. Retrying soon.",flush=True)
        time.sleep(90)


def tick():
    with db() as con:
        rows=con.execute("""SELECT id,scope FROM chats WHERE state='writing'
                         OR (state IN ('open','confirm') AND active<=?)""",(time.time()-1800,)).fetchall()
    for cid,scope in rows:
        with lock(cid):
            c=load(cid,scope!="demo")
            if c["state"]=="writing":
                try: write(c)
                except Failure: pass
                continue
            prev=c["state"]
            reply=due(c,time.time()-c["active"])
            if reply: message(c,"agent",reply)
            if prev!=c["state"]: record(c,"Assigned to operations")
            if reply or prev!=c["state"]: save(c)


def worker():
    while True:
        time.sleep(30)
        tick()


if __name__=="__main__":
    for fn in (poll,worker):
        threading.Thread(target=fn,daemon=True).start()
    serve(app,host=os.getenv("HOST","0.0.0.0"),port=int(os.getenv("PORT","8080")),threads=10)
