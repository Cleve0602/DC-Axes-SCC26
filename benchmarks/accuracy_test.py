"""Reconstructed evaluation driver. Run on compute4 with production inference stopped."""
import csv, json, os, subprocess, sys, time, urllib.request
from pathlib import Path
BASE=Path.home()/'campusgpt'; BIN=BASE/'llama-bin/llama-b12969'
sys.path.insert(0,str(BASE/'rag'))
import rag_client
MODELS={'135M-Q4':'smollm2-135m-q4.gguf','135M-Q8':'smollm2-135m-q8.gguf','360M-Q4':'smollm2-360m-q4.gguf'}
QUESTIONS=['What is DNS?','What is DHCP?','What is TCP?','What is SSH?','What is an Ethernet cable?']
URL='http://127.0.0.1:8081'
def local_generate(payload): return rag_client.post_json(URL+'/v1/chat/completions',payload,timeout=180),'compute4'
def ready(p):
    for _ in range(120):
        if p.poll() is not None: raise RuntimeError('Server exited')
        try:
            with urllib.request.urlopen(URL+'/health',timeout=2) as r:
                if json.load(r).get('status')=='ok': return
        except Exception: pass
        time.sleep(1)
    raise RuntimeError('Readiness timeout')
def main():
    rag_client.generate=local_generate
    env=os.environ.copy(); env['LD_LIBRARY_PATH']=str(BIN)+':'+env.get('LD_LIBRARY_PATH','')
    run=time.time_ns(); (BASE/'results').mkdir(exist_ok=True); (BASE/'logs').mkdir(exist_ok=True)
    path=BASE/f'results/accuracy-{run}.jsonl'
    fields=['model','mode','question','answer','latency_seconds','retrieval_ms','prompt_tokens','generated_tokens','finish_reason','score','notes','error']
    with path.open('w') as out, path.with_suffix('.csv').open('w',newline='') as cf:
        writer=csv.DictWriter(cf,fieldnames=fields);writer.writeheader()
        for model,filename in MODELS.items():
            with (BASE/f'logs/accuracy-{model}-{run}.log').open('w') as log:
                p=subprocess.Popen([str(BIN/'llama-server'),'-m',str(BASE/'models'/filename),'--host','127.0.0.1','--port','8081','-t','4','-c','1024','-b','64','-ub','64','-ngl','0','--parallel','1'],stdout=log,stderr=subprocess.STDOUT,env=env)
                try:
                    ready(p)
                    for mode in ['baseline','rag']:
                        for q in QUESTIONS:
                            row={'model':model,'mode':mode,'question':q}
                            try:
                                r=rag_client.ask(q,use_rag=mode=='rag'); u=r.get('usage',{})
                                row.update(answer=r['answer'],latency_seconds=r['total_seconds'],retrieval_ms=r['retrieval_ms'],prompt_tokens=u.get('prompt_tokens'),generated_tokens=u.get('completion_tokens'),finish_reason=r.get('finish_reason'))
                            except Exception as e: row['error']=str(e)
                            print(row,flush=True);out.write(json.dumps(row)+'\n');out.flush();writer.writerow(row);cf.flush()
                finally:
                    p.terminate()
                    try: p.wait(timeout=15)
                    except subprocess.TimeoutExpired: p.kill();p.wait()
    print(path)
if __name__=='__main__': main()
