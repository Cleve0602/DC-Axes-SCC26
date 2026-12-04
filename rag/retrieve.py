"""Reconstructed keyword retrieval compatible with CampusGPT's API."""
import re, sqlite3, shutil, time
from index_documents import DB, SNAPSHOT
STOP = set('what is are a an the of to in on for and or how does do did can you explain me about it its with'.split())

def retrieve(question, limit=2):
    start = time.perf_counter()
    terms = list(dict.fromkeys(t for t in re.findall(r'\w+', question.lower()) if t not in STOP))
    if not terms: return {'passages': [], 'retrieval_ms': 0.0}
    if not DB.exists():
        DB.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SNAPSHOT, DB)
    query = ' OR '.join('"'+t+'"' for t in terms)
    with sqlite3.connect(DB) as conn:
        rows = conn.execute('SELECT source, chunk_id, content FROM passages WHERE passages MATCH ? ORDER BY bm25(passages) LIMIT ?', (query,limit)).fetchall()
    return {'passages':[dict(zip(('source','chunk_id','content'),r)) for r in rows], 'retrieval_ms':round((time.perf_counter()-start)*1000,3)}

if __name__ == '__main__':
    while True:
        q=input('Ask a question: ')
        if q.lower()=='exit': break
        print(retrieve(q))
