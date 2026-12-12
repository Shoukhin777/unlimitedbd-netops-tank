# Created and owned by Shoukhin.
import json,re
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit:raise ValueError("invalid text")
    return x
import sqlite3,collections
def tokens(s):return re.findall(r"[^\W_]+",s.casefold())
def run(d,db=":memory:"):
    c=sqlite3.connect(db,timeout=5);c.row_factory=sqlite3.Row
    try:
        c.execute("CREATE TABLE IF NOT EXISTS docs(id TEXT PRIMARY KEY,title TEXT,body TEXT,tags TEXT,revision INTEGER)");c.commit();out=[]
        with c:
            c.execute("BEGIN IMMEDIATE")
            for x in rows(d["operations"],100):
                a=x["action"]
                if a=="put":
                    i=ident(x["id"]);title=text(x["title"],200);body=text(x["body"],20000);tags=sorted(set(ident(t) for t in rows(x["tags"],30)))
                    c.execute("INSERT INTO docs VALUES(?,?,?,?,1) ON CONFLICT(id) DO UPDATE SET title=excluded.title,body=excluded.body,tags=excluded.tags,revision=docs.revision+1",(i,title,body,json.dumps(tags)))
                    out.append({"id":i,"revision":c.execute("SELECT revision FROM docs WHERE id=?",(i,)).fetchone()[0]})
                elif a=="get":
                    i=ident(x["id"]);r=c.execute("SELECT * FROM docs WHERE id=?",(i,)).fetchone()
                    out.append({"document":dict(r, tags=json.loads(r["tags"])) if r else None})
                elif a=="search":
                    q=set(tokens(text(x["query"],500)));k=num(x["k"],1,100)
                    if not q:raise ValueError("no search terms")
                    docs=c.execute("SELECT * FROM docs ORDER BY id LIMIT 1001").fetchall()
                    if len(docs)>1000:raise ValueError("catalog limit")
                    matches=[]
                    for r in docs:
                        counts=collections.Counter(tokens(r["body"]));heading=set(tokens(r["title"]+" "+r["tags"]))
                        score=sum(min(10,counts[t])+3*(t in heading) for t in q)
                        if score:matches.append((-score,r["id"],r["title"],r["revision"]))
                    out.append({"matches":[{"score":-s,"id":i,"title":t,"revision":v} for s,i,t,v in sorted(matches)[:k]]})
                else:raise ValueError("unknown action")
            if c.execute("SELECT count(*) FROM docs").fetchone()[0]>1000 or len(json.dumps(out))>1000000:raise ValueError("catalog or output limit")
        return {"results":out}
    finally:c.close()
