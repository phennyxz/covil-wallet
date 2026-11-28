import hashlib
import json
import stat
import zipfile
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from ca import b64

def load_key(path, password):
    key = serialization.load_pem_private_key(Path(path).read_bytes(), password.encode())
    if not isinstance(key, Ed25519PrivateKey):
        raise ValueError("Chave não é Ed25519")
    return key

def key_id(key):
    raw = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return "ed25519-sha256:" + hashlib.sha256(raw).hexdigest()

def sign_message(key, message):
    return b64(key.sign(message.encode("utf-8")))

def strict_json(data):
    def pairs(items):
        result = {}
        for k,v in items:
            if k in result:
                raise ValueError("JSON duplicado")
            result[k] = v
        return result
    return json.loads(data.decode("utf-8"), object_pairs_hook=pairs)

def sign_package(key, source, destination):
    source, destination = Path(source), Path(destination)
    if source.suffix.lower() not in (".sdp", ".vlg"):
        raise ValueError("Selecione SDP ou VLG")
    with zipfile.ZipFile(source) as z:
        infos = z.infolist()
        if len(infos)>1000 or sum(i.file_size for i in infos)>64*1024*1024:
            raise ValueError("Pacote excede limites locais")
        files = {}
        for i in infos:
            p = i.filename
            mode = stat.S_IFMT(i.external_attr >> 16)
            if p in files or p != i.orig_filename or any(x in ("",".","..") for x in p.split("/")) or "\\" in p or ":" in p or mode not in (0,stat.S_IFREG) or i.flag_bits & 1 or i.compress_type not in (0,8):
                raise ValueError("Entrada ZIP inválida")
            files[p] = z.read(i)
    if "signature.json" in files:
        raise ValueError("Pacote já assinado")
    if "sdp.json" not in files or (source.suffix.lower()==".vlg" and "manifest.json" not in files):
        raise ValueError("Manifesto ausente")
    if strict_json(files["sdp.json"]).get("sdpVersion")!="0.1":
        raise ValueError("Versão SDP incompatível")
    raw = files["integrity.json"]
    inv = strict_json(raw)
    expected = [{"path":p,"size":len(files[p]),"sha256":hashlib.sha256(files[p]).hexdigest()} for p in sorted(files,key=lambda p:p.encode("utf-8")) if p!="integrity.json"]
    if inv.get("sdpVersion")!="0.1" or inv.get("algorithm")!="sha256" or inv.get("files")!=expected:
        raise ValueError("Inventário divergente")
    files["signature.json"] = json.dumps({"sdpVersion":"0.1","algorithm":"Ed25519","keyId":key_id(key),"signature":b64(key.sign(b"SDP-INTEGRITY-v1\n"+raw))}).encode()
    with destination.open("xb") as stream:
        try:
            with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_DEFLATED) as out:
                for p,data in files.items():
                    out.writestr(p,data)
        except BaseException:
            destination.unlink(missing_ok=True)
            raise
