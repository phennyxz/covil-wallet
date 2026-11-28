import hashlib, json, zipfile
from pathlib import Path
import argparse

HTML = '''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Snake teste</title><style>body{background:#17251c;color:white;text-align:center;font-family:sans-serif}canvas{max-width:95%;background:#101810}button{padding:12px}</style><h2>Snake</h2><canvas id="board" width="320" height="320"></canvas><p id="score"></p><button onclick="turn(0,-1)">↑</button><button onclick="turn(-1,0)">←</button><button onclick="turn(0,1)">↓</button><button onclick="turn(1,0)">→</button><button onclick="reset()">Reiniciar</button><script>
const ctx=document.getElementById('board').getContext('2d');let snake,dir,next,food,over;
function reset(){snake=[[10,10]];dir=[1,0];next=dir;over=false;spawn();draw()}
function spawn(){let free=[];for(let y=0;y<20;y++)for(let x=0;x<20;x++)if(!snake.some(p=>p[0]===x&&p[1]===y))free.push([x,y]);food=free[Math.floor(Math.random()*free.length)];if(!food)over=true}
function turn(x,y){if(x!==-dir[0]||y!==-dir[1])next=[x,y]}
function draw(){ctx.fillStyle='#101810';ctx.fillRect(0,0,320,320);ctx.fillStyle='#78dd83';for(const [x,y] of snake)ctx.fillRect(x*16,y*16,15,15);if(food){ctx.fillStyle='#ff765f';ctx.fillRect(food[0]*16,food[1]*16,15,15)}document.getElementById('score').textContent='Pontos: '+(snake.length-1)+(over?' — Fim de jogo':'')}
function tick(){if(over)return;dir=next;let x=snake[0][0]+dir[0],y=snake[0][1]+dir[1];let eat=food&&x===food[0]&&y===food[1];if(x<0||x>=20||y<0||y>=20||snake.slice(0,eat?snake.length:-1).some(p=>p[0]===x&&p[1]===y)){over=true;draw();return}snake.unshift([x,y]);if(eat)spawn();else snake.pop();draw()}
const moves={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]};addEventListener('keydown',e=>{if(moves[e.key]){e.preventDefault();turn(...moves[e.key])}});reset();setInterval(tick,150);
</script></html>'''

def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2)+'\n').encode('utf-8')

def manifest(id,name,kind):
    return dict(sdpVersion='0.1',id=id,name=name,version='1.0.0',kind=kind,purpose='Teste local de assinatura COVIL Wallet',creator={'id':'org.example.wallet-test','name':'Autor de teste'},profiles=[])

def pack(path, files):
    inv=[dict(path=p,size=len(files[p]),sha256=hashlib.sha256(files[p]).hexdigest()) for p in sorted(files,key=lambda p:p.encode('utf-8'))]
    files={**files,'integrity.json':encode(dict(sdpVersion='0.1',algorithm='sha256',files=inv))}
    with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for p,b in sorted(files.items()): z.writestr(p,b)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for i in inv: assert hashlib.sha256(z.read(i['path'])).hexdigest()==i['sha256']
    print(path)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=Path('pacotes-teste'));args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    doc=manifest('org.example.document-test','Documento de teste','document')
    pack(args.output/'documento-teste.sdp',{'sdp.json':encode(doc),'payload/documento.txt':'Documento experimental para verificar assinatura e integridade.\n'.encode()})
    game=manifest('org.example.snake-test','Snake teste','game')
    m=dict(schemaVersion='0.1',id=game['id'],name=game['name'],version=game['version'],entry='index.html',runtime='web',display=dict(mode='emulator',orientation='portrait',aspectRatio='1:1'),input=dict(actions=['up','down','left','right','pause']),capabilities=dict(required=['input.buttons','output.graphics'],optional=[]))
    game['profiles']=[dict(id='org.covil.runtime',version='0.1',config=dict(entry=m['entry'],requiredCapabilities=m['capabilities']['required'],optionalCapabilities=[],actions=m['input']['actions']))]
    pack(args.output/'snake-teste.vlg',{'sdp.json':encode(game),'manifest.json':encode(m),'index.html':HTML.encode()})
if __name__=='__main__': main()
