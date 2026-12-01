"""Disk-backed provenance store for complete, resumable private harvests."""
import hashlib,json,sqlite3,time
from pathlib import Path
from .core import clean,digest,now

class Node(dict):
    def __init__(self,store,id,value):super().__init__(value);self.store=store;self.id=id
    def __setitem__(self,key,value):
        super().__setitem__(key,value)
        if key=='status':self.store.db.execute('UPDATE nodes SET status=? WHERE id=?',(value,self.id))
class Nodes:
    def __init__(self,store):self.store=store
    def __getitem__(self,id):
        r=self.store.db.execute('SELECT * FROM nodes WHERE id=?',(id,)).fetchone()
        if r is None:raise KeyError(id)
        return Node(self.store,id,dict(id=r['id'],kind=r['kind'],label=r['label'],status=r['status'],properties=json.loads(r['properties']),conflicts=[dict(x) for x in self.store.db.execute('SELECT * FROM property_conflicts WHERE node=?',(id,))]))
class Receipts:
    def __init__(self,store):self.store=store
    def __getitem__(self,id):
        r=self.store.db.execute('SELECT r.*,s.sha256 FROM receipts r JOIN sources s ON s.id=r.source WHERE r.id=?',(id,)).fetchone()
        if r is None:raise KeyError(id)
        return dict(r)

class FullStore:
    def __init__(self,path):
        self.path=Path(path);self.db=sqlite3.connect(str(path),timeout=60);self.db.row_factory=sqlite3.Row
        self.db.executescript('''PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA cache_size=-48000;
CREATE TABLE IF NOT EXISTS sources(id TEXT PRIMARY KEY,uri TEXT,sha256 TEXT,kind TEXT,bytes INTEGER DEFAULT 0,meta TEXT DEFAULT '{}');
CREATE TABLE IF NOT EXISTS receipts(id TEXT PRIMARY KEY,source TEXT,locator TEXT,excerpt TEXT);
CREATE TABLE IF NOT EXISTS nodes(id TEXT PRIMARY KEY,kind TEXT,label TEXT,status TEXT,properties TEXT);
CREATE TABLE IF NOT EXISTS node_evidence(node TEXT,receipt TEXT,PRIMARY KEY(node,receipt));
CREATE TABLE IF NOT EXISTS edges(source TEXT,relation TEXT,target TEXT,receipt TEXT,status TEXT,PRIMARY KEY(source,relation,target,receipt));
CREATE TABLE IF NOT EXISTS documents(id INTEGER PRIMARY KEY,sha TEXT UNIQUE,title TEXT,body TEXT,role TEXT);
CREATE TABLE IF NOT EXISTS occurrences(document INTEGER,receipt TEXT,project TEXT,node TEXT,PRIMARY KEY(document,receipt));
CREATE VIRTUAL TABLE IF NOT EXISTS search USING fts5(title,body,content='documents',content_rowid='id',tokenize='unicode61');
CREATE TABLE IF NOT EXISTS coverage(source TEXT PRIMARY KEY,kind TEXT,status TEXT,details TEXT,updated TEXT);
CREATE TABLE IF NOT EXISTS issues(id INTEGER PRIMARY KEY,source TEXT,message TEXT);
CREATE TABLE IF NOT EXISTS property_conflicts(node TEXT,property TEXT,old_value TEXT,new_value TEXT,receipt TEXT,PRIMARY KEY(node,property,old_value,new_value,receipt));
CREATE TABLE IF NOT EXISTS review_cases(id TEXT PRIMARY KEY,title TEXT,payload TEXT);
CREATE INDEX IF NOT EXISTS edge_target ON edges(target);
CREATE INDEX IF NOT EXISTS evidence_node ON node_evidence(node);
CREATE INDEX IF NOT EXISTS occurrence_project ON occurrences(project);
CREATE INDEX IF NOT EXISTS occurrence_receipt ON occurrences(receipt);
CREATE INDEX IF NOT EXISTS receipt_source ON receipts(source);
CREATE INDEX IF NOT EXISTS source_uri ON sources(uri);
CREATE INDEX IF NOT EXISTS node_kind ON nodes(kind);
''')
        self.nodes=Nodes(self);self.receipts=Receipts(self);self.stats={};self.cache_uri=None;self.cache_data=None;self.cache_sha=None;self.cache_source=None;self.operations=0
    def tick(self):
        self.operations+=1
        if self.operations%3000==0:self.db.commit()
    def begin_source(self,uri,kind='',meta=None,version=None):
        id=(self.cache_source if version is None and uri==self.cache_uri and self.cache_source else digest(uri+('\0'+version if version else ''))[:32]);self.db.execute('INSERT OR IGNORE INTO sources(id,uri,kind,meta) VALUES(?,?,?,?)',(id,uri,kind,json.dumps(meta or {})));return id
    def end_source(self,id,sha,size,meta=None):
        self.db.execute('UPDATE sources SET sha256=?,bytes=?,meta=? WHERE id=?',(sha,size,json.dumps(meta or {}),id))
    def receipt(self,source,locator,excerpt=''):
        id=digest(source+'\0'+locator)[:32]
        self.db.execute('INSERT OR IGNORE INTO receipts VALUES(?,?,?,?)',(id,source,locator,clean(excerpt)[:1600]));self.tick();return id
    def source(self,uri,content,locator='',excerpt='',content_hash=None):
        if content_hash:sha=content_hash
        elif self.cache_uri==uri and self.cache_data is content:sha=self.cache_sha
        else:sha=digest(content);self.cache_uri=uri;self.cache_data=content;self.cache_sha=sha
        source=self.begin_source(uri,'source',version=sha);self.cache_uri=uri;self.cache_data=content;self.cache_sha=sha;self.cache_source=source;self.db.execute('UPDATE sources SET sha256=?,bytes=? WHERE id=?',(sha,len(content),source))
        return self.receipt(source,locator,excerpt)
    def node(self,kind,key,label,evidence,**props):
        id='urn:ontology-bridge:'+kind.lower()+':'+digest(key)[:24]
        status='proposed' if kind in ('Statement','ConceptCandidate','TableCandidate','MappingCandidate') else 'extracted'
        inserted=self.db.execute('INSERT OR IGNORE INTO nodes VALUES(?,?,?,?,?)',(id,kind,clean(label)[:240],status,json.dumps(props,ensure_ascii=False))).rowcount
        if not inserted:
            old=self.db.execute('SELECT properties,label FROM nodes WHERE id=?',(id,)).fetchone();values=json.loads(old[0])
            added=False
            if old[1]!=clean(label)[:240]:
                self.db.execute('INSERT OR IGNORE INTO property_conflicts VALUES(?,?,?,?,?)',(id,'__label__',json.dumps(old[1]),json.dumps(clean(label)[:240]),evidence or ''))
                self.db.execute("UPDATE nodes SET status='proposed' WHERE id=?",(id,))
            for key,value in props.items():
                if key not in values:values[key]=value;added=True
                elif values[key]!=value:
                    self.db.execute('INSERT OR IGNORE INTO property_conflicts VALUES(?,?,?,?,?)',(id,key,json.dumps(values[key]),json.dumps(value),evidence or ''))
                    self.db.execute("UPDATE nodes SET status='proposed' WHERE id=?",(id,))
            if added:self.db.execute('UPDATE nodes SET properties=? WHERE id=?',(json.dumps(values,ensure_ascii=False),id))
        if evidence:self.db.execute('INSERT OR IGNORE INTO node_evidence VALUES(?,?)',(id,evidence))
        self.tick();return id
    def edge(self,source,relation,target,evidence,status='extracted'):
        self.db.execute('INSERT OR IGNORE INTO edges VALUES(?,?,?,?,?)',(source,relation,target,evidence or '',status));self.tick()
    def issue(self,source,message):
        self.db.execute('INSERT INTO issues(source,message) VALUES(?,?)',(str(source),message));self.tick()
    def covered(self,source,kind,status,details):
        self.db.execute('INSERT OR REPLACE INTO coverage VALUES(?,?,?,?,?)',(source,kind,status,json.dumps(details),now()));self.db.commit()
    def done(self,source):
        r=self.db.execute('SELECT status FROM coverage WHERE source=?',(source,)).fetchone();return bool(r and r[0] in ('complete','empty','excluded'))
    def document(self,title,body,role,receipt,project='',node=''):
        body=clean(body);sha=digest(role+'\0'+body)
        self.db.execute('INSERT OR IGNORE INTO documents(sha,title,body,role) VALUES(?,?,?,?)',(sha,clean(title)[:240],body,role))
        id=self.db.execute('SELECT id FROM documents WHERE sha=?',(sha,)).fetchone()[0]
        self.db.execute('INSERT OR IGNORE INTO occurrences VALUES(?,?,?,?)',(id,receipt,project,node));self.tick();return id
    def index(self):
        self.db.commit();self.db.execute("INSERT INTO search(search) VALUES('rebuild')");self.db.commit()
    def summary(self):
        result={t:self.db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ('sources','receipts','nodes','edges','documents','occurrences','coverage','issues')}
        result['kinds']={r[0]:r[1] for r in self.db.execute('SELECT kind,count(*) FROM nodes GROUP BY kind')}
        result['coverage_status']={r[0]:r[1] for r in self.db.execute('SELECT status,count(*) FROM coverage GROUP BY status')};return result
    def close(self):self.db.commit();self.db.execute('PRAGMA wal_checkpoint(TRUNCATE)');self.db.close()

def check_database(path):
    """Read-only physical and provenance-link integrity; does not certify claim truth."""
    from urllib.parse import quote
    db=sqlite3.connect('file:'+quote(str(Path(path).resolve()),safe='/')+'?mode=ro',uri=True)
    try:
        physical=db.execute('PRAGMA quick_check').fetchall()
        checks={
            'dangling_receipt_sources':'SELECT count(*) FROM receipts r LEFT JOIN sources s ON s.id=r.source WHERE s.id IS NULL',
            'dangling_node_evidence':'SELECT count(*) FROM node_evidence e LEFT JOIN nodes n ON n.id=e.node LEFT JOIN receipts r ON r.id=e.receipt WHERE n.id IS NULL OR r.id IS NULL',
            'dangling_edges':"SELECT count(*) FROM edges e LEFT JOIN nodes a ON a.id=e.source LEFT JOIN nodes b ON b.id=e.target LEFT JOIN receipts r ON r.id=e.receipt WHERE a.id IS NULL OR b.id IS NULL OR (e.receipt!='' AND r.id IS NULL)",
            'dangling_occurrences':'SELECT count(*) FROM occurrences o LEFT JOIN documents d ON d.id=o.document LEFT JOIN receipts r ON r.id=o.receipt WHERE d.id IS NULL OR r.id IS NULL',
        }
        counts={name:db.execute(sql).fetchone()[0] for name,sql in checks.items()}
        errors=[name for name,count in counts.items() if count]
        if physical!=[('ok',)]:errors.append('SQLite quick_check failed')
        return {'errors':errors,'counts':counts,'physical_check':[r[0] for r in physical],'scope':'Physical storage and evidence links; not semantic truth, current deployment state, or full OKF conformance'}
    finally:db.close()
