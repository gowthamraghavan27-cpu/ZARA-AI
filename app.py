import gradio as gr
import re, ast, operator, difflib
from ddgs import DDGS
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
            results=list(DDGS().text(message[:300],max_results=3))
            if results:return 'Web search results (not independently verified):\n\n'+'\n\n'.join(str(r.get('title',''))+'\n'+str(r.get('body',''))+'\n'+str(r.get('href','')) for r in results)
        except Exception:return 'Web search is temporarily unavailable.'
    return 'I have not learned that yet. You can teach me using the Learning tab.'
def teach(q,a,memory):
    q=q.strip().lower().rstrip('?'); a=a.strip()
    if not q or not a:return memory,'Enter both a question and an answer.'
    if len(q)>300 or len(a)>4000 or len(memory)>=500:return memory,'Learning limit reached.'
    return {**memory,q:a},'Learned for this session!'
with gr.Blocks(title='ZARA AI V12') as demo:
    gr.Markdown('# ZARA AI V12\nIndependent learning assistant · No paid AI API')
    memory=gr.State({})
    with gr.Tab('Chat'):
        web=gr.Checkbox(label='Allow web search (sends your question to a search provider)',value=False)
        gr.ChatInterface(respond,additional_inputs=[memory,web])
    with gr.Tab('Learning'):
        q=gr.Textbox(label='Question'); a=gr.Textbox(label='Answer'); status=gr.Textbox(label='Status',interactive=False)
        gr.Button('Teach ZARA').click(teach,[q,a,memory],[memory,status])
        gr.Markdown('Learning is private to this session and resets when the session ends.')
if __name__=='__main__':demo.launch()
