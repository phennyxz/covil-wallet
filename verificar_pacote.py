import sys, json, hashlib, base64, zipfile
from urllib.request import urlopen
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def decode(s):
    b = base64.urlsafe_b64decode(s + '=' * (-len(s)%4))
    if base64.urlsafe_b64encode(b).decode().rstrip('=') != s:
        raise ValueError('Base64URL não canônico')
    return b

def verify(path, report=print):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names)!=len(set(names)) or sum(i.file_size for i in z.infolist())>64*1024*1024:
            raise ValueError('ZIP duplicado ou acima do limite')
        raw=z.read('integrity.json')
        inv=json.loads(raw)
        sig=json.loads(z.read('signature.json'))
        kid=sig['keyId']
        if sig['algorithm']!='Ed25519' or not kid.startswith('ed25519-sha256:') or len(kid)!=len('ed25519-sha256:')+64 or any(c not in '0123456789abcdef' for c in kid.split(':')[1]):
            raise ValueError('Algoritmo ou identificador inválido')
        with urlopen('https://covilca--covil-ca.us-east4.hosted.app/v1/keys/'+kid,timeout=20) as r:
            record=json.load(r)
        key=record['key']; public=decode(key['publicKey'])
        report('Chave: '+kid)
        if key['id']!=kid or 'ed25519-sha256:'+hashlib.sha256(public).hexdigest()!=kid:
            raise ValueError('Fingerprint divergente')
        Ed25519PublicKey.from_public_bytes(public).verify(decode(sig['signature']),b'SDP-INTEGRITY-v1\n'+raw)
        report('OK: assinatura Ed25519 válida')
        expected=[]
        for name in sorted(set(names)-{'integrity.json','signature.json'},key=lambda p:p.encode('utf-8')):
            data=z.read(name)
            expected.append(dict(path=name,size=len(data),sha256=hashlib.sha256(data).hexdigest()))
        if inv.get('sdpVersion')!='0.1' or inv.get('algorithm')!='sha256' or inv['files']!=expected:
            raise ValueError('Inventário divergente')
        print('OK: hashes e inventário conferem')
        print('Estado da chave no CA:',key['state'])
        if sig.get('sdpVersion')!='0.1':
            print('AVISO: envelope sem versão SDP válida; não conforme ao Core 0.1')
        else:
            report('OK: versão do envelope SDP 0.1')
        return key['state']=='active' and sig.get('sdpVersion')=='0.1'

if __name__=='__main__':
    if len(sys.argv)<2: sys.exit('Uso: python verificar_pacote.py PACOTE [PACOTE ...]')
    ok=True
    for path in sys.argv[1:]:
        print('\nPacote:',path)
        try: ok=verify(path) and ok
        except Exception as e:
            print('FALHA:',type(e).__name__,str(e)); ok=False
    sys.exit(0 if ok else 1)
