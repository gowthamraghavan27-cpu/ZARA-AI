import re, ast, operator, difflib

BASE={'what is your name':'I am ZARA, an independent learning assistant.','what is photosynthesis':'Plants use light energy to convert water and carbon dioxide into sugars and oxygen.','hello':'Hello! How can I help?'}
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}
def calc(n):
    if isinstance(n,ast.Constant) and type(n.value) in (int,float) and abs(n.value)<1e12:return n.value
    if isinstance(n,ast.BinOp) and type(n.op) in OPS:
        v=OPS[type(n.op)](calc(n.left),calc(n.right))
        if abs(v)<1e15:return v
    raise ValueError('Unsupported expression')
def respond(message,history,memory,web):
    q=message.strip().lower().rstrip('?')
    if not q:return 'Please enter a question.'
    if len(q)<100 and re.fullmatch(r'[0-9. +*/()\-]+',q):
        try:return str(calc(ast.parse(q,mode='eval').body))
        except Exception:return 'Unable to calculate that expression.'
    facts={**BASE,**memory}
    if q in facts:return facts[q]
    matches=difflib.get_close_matches(q,list(facts),n=1,cutoff=.82)
    if matches:return 'Closest learned answer: '+facts[matches[0]]
    if web:
        try:
            from ddgs import DDGS
            results=list(DDGS().text(message[:300],max_results=3))
            if results:return 'Web search results (not independently verified):\n\n'+'\n\n'.join(str(r.get('title',''))+'\n'+str(r.get('body',''))+'\n'+str(r.get('href','')) for r in results)
        except Exception:return 'Web search is temporarily unavailable.'
    return 'I have not learned that yet. You can teach me using the Learning tab.'

HTML='<!doctype html><html><meta name="viewport" content="width=device-width, initial-scale=1"><title>ZARA AI</title><style>body{font:16px system-ui;background:#101827;color:#eee;max-width:760px;margin:35px auto;padding:16px}input,textarea,button{font:inherit;padding:12px;border-radius:9px;border:1px solid #64748b;margin:5px 0;box-sizing:border-box}input,textarea{width:100%;background:#202d40;color:white}button{background:#6366f1;color:white;cursor:pointer}#chat{min-height:180px;white-space:pre-wrap;overflow-wrap:anywhere}section{background:#192438;padding:18px;border-radius:14px;margin:16px 0}</style><h1>ZARA AI V12</h1><p>Independent learning assistant</p><section id="chat" aria-live="polite">ZARA: Hello! Ask me a question.</section><form id="ask"><input id="q" placeholder="Ask ZARA" required maxlength="500"><label><input style="width:auto" type="checkbox" id="web"> Allow web search (sends question to search provider)</label><br><button>Send</button></form><section><h2>Teach ZARA</h2><input id="tq" placeholder="Question" maxlength="300"><textarea id="ta" placeholder="Answer" maxlength="4000"></textarea><button id="teach">Teach</button><p id="status"></p><button id="clear">Clear saved learning</button></section><script>const $=id=>document.getElementById(id);let memory={};try{memory=JSON.parse(localStorage.getItem(\'zaraFacts\')||\'{}\')}catch(e){};function line(t){$(\'chat\').append(document.createTextNode(\'\\n\\n\'+t))} $(\'ask\').onsubmit=async e=>{e.preventDefault();let q=$(\'q\').value;$(\'q\').value=\'\';line(\'You: \'+q);try{let r=await fetch(\'/ask\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify({q,memory,web:$(\'web\').checked})});let j=await r.json();line(\'ZARA: \'+j.answer)}catch(e){line(\'ZARA: Server unavailable. Try again.\')}};$(\'teach\').onclick=()=>{let q=$(\'tq\').value.trim().toLowerCase().replace(/\\?+$/,\'\');let a=$(\'ta\').value.trim();if(!q||!a)return;$(\'status\').textContent=\'Learned!\';if(Object.keys(memory).length>=100&&!Object.hasOwn(memory,q)){$(\'status\').textContent=\'Learning limit reached\';return}memory={...memory,[q]:a};try{localStorage.setItem(\'zaraFacts\',JSON.stringify(memory))}catch(e){$(\'status\').textContent=\'Learned for this page only\'}};$(\'clear\').onclick=()=>{memory={};localStorage.removeItem(\'zaraFacts\');$(\'status\').textContent=\'Cleared\'}</script></html>'
from flask import Flask, request, jsonify
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=512*1024
@app.get('/')
def home():return HTML
@app.post('/ask')
def ask():
    d=request.get_json(silent=True) or {}
    if not isinstance(d,dict):return jsonify(answer='Invalid request'),400
    q=d.get('q',''); m=d.get('memory',{})
    if not isinstance(q,str) or not isinstance(m,dict):return jsonify(answer='Invalid request'),400
    m={k[:300]:v[:4000] for k,v in list(m.items())[:100] if isinstance(k,str) and isinstance(v,str)}
    return jsonify(answer=respond(q[:500],[],m,d.get('web') is True))
if __name__=='__main__':
    import os
    app.run(host='0.0.0.0',port=int(os.environ.get('PORT',5000)))
