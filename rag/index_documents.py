"""Reconstructed indexer; see docs/PROVENANCE.md."""
import re, sqlite3, shutil, time
from pathlib import Path
BASE = Path.home() / 'campusgpt'
DB = Path('/dev/shm/campusgpt/knowledge.db')
SNAPSHOT = BASE / 'data/knowledge.db'

def index():
    start = time.perf_counter()
    DB.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
    temporary = DB.with_suffix('.tmp')
    temporary.unlink(missing_ok=True)
    count = 0
    with sqlite3.connect(temporary) as conn:
        conn.execute("CREATE VIRTUAL TABLE passages USING fts5(source UNINDEXED, chunk_id UNINDEXED, content, tokenize='porter unicode61')")
        for doc in sorted((BASE / 'documents').glob('*.txt')):
            chunk_id = 0
            for paragraph in re.split(r'\n\s*\n', doc.read_text(encoding='utf-8')):
                words = paragraph.split()
                for offset in range(0, len(words), 75):
                    chunk_id += 1
                    conn.execute('INSERT INTO passages VALUES (?,?,?)', (doc.name, chunk_id, ' '.join(words[offset:offset+90])))
                    count += 1
                    if offset + 90 >= len(words): break
    temporary.replace(DB)
    shutil.copyfile(DB, SNAPSHOT)
    print(f'Indexed {count} passages; {DB.stat().st_size} bytes; {time.perf_counter()-start:.4f} s')

if __name__ == '__main__': index()
