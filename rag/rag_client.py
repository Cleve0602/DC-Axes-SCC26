"""Reconstruction of v3 prompts, inference routing and response schema."""
import json, time, urllib.request
from pathlib import Path
from worker_pool import generate
RETRIEVAL_URL='http://10.10.0.104:5001/retrieve'
MAX_TOKENS=80
TEMP=0.1
REPEAT_PENALTY=1.15

def post_json(url,data,timeout=120):
    req=urllib.request.Request(url,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'},method='POST')
    with urllib.request.urlopen(req,timeout=timeout) as response: return json.load(response)

def ask(question,use_rag=True):
    start=time.perf_counter(); passages=[]; retrieval_ms=0
    if use_rag:
        retrieved=post_json(RETRIEVAL_URL,{'question':question},timeout=10)
        passages=retrieved['passages']; retrieval_ms=retrieved['retrieval_ms']
    evidence=[{'document':p['source'],'chunk':p['chunk_id'],'content':p['content']} for p in passages]
    base={'evidence':evidence,'sources':[{'document':p['document'],'chunk':p['chunk']} for p in evidence],'retrieval_ms':retrieval_ms,'mode':'rag' if use_rag else 'baseline','configuration':{'prompt_version':'v3','max_tokens':MAX_TOKENS,'temperature':TEMP,'repeat_penalty':REPEAT_PENALTY}}
    if use_rag and not passages:
        return {**base,'answer':'No matching information was found in the educational knowledge base.','worker':'compute5','total_seconds':round(time.perf_counter()-start,3),'usage':{},'timings':{},'finish_reason':'no_match'}
    if use_rag:
        context='\n\n'.join(p['content'] for p in passages)
        prompt=f'Reference:\n{context}\n\nQuestion: {question}\n\nAnswer using only the reference. Write exactly two factual sentences. Explain the meaning and purpose. Do not use lists or repeat information. If the reference does not answer the question, say you do not know.'
    else:
        prompt=f'Question: {question}\n\nWrite exactly two factual sentences. Explain the meaning and purpose. Do not use lists or repeat information.'
    result,worker=generate({'messages':[{'role':'user','content':prompt}],'max_tokens':MAX_TOKENS,'temperature':TEMP,'repeat_penalty':REPEAT_PENALTY,'stream':False,'cache_prompt':False})
    choice=result['choices'][0]
    return {**base,'answer':choice['message']['content'],'worker':worker,'total_seconds':round(time.perf_counter()-start,3),'usage':result.get('usage',{}),'timings':result.get('timings',{}),'finish_reason':choice.get('finish_reason'),'model':result.get('model')}

if __name__=='__main__':
    while True:
        q=input('Ask a question: ')
        if q.lower()=='exit': break
        result=ask(q); print(json.dumps(result,indent=2))
        path=Path.home()/'campusgpt/results/rag-tests-v3.jsonl'; path.parent.mkdir(exist_ok=True)
        with path.open('a') as f: f.write(json.dumps({'question':q,**result})+'\n')
