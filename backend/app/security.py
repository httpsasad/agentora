import hashlib,hmac,base64,json,time,os
from .config import JWT_SECRET
def hash_password(pw:str)->str:
    salt=os.urandom(16); dk=hashlib.pbkdf2_hmac("sha256",pw.encode(),salt,120000)
    return f"pbkdf2${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"
def verify_password(pw:str,stored:str)->bool:
    try:
        _,salt,dk=stored.split("$")
        calc=hashlib.pbkdf2_hmac("sha256",pw.encode(),base64.b64decode(salt),120000)
        return hmac.compare_digest(base64.b64encode(calc).decode(),dk)
    except Exception: return False
def _b64(b:bytes)->str: return base64.urlsafe_b64encode(b).decode().rstrip("=")
def create_token(user_id:int)->str:
    header=_b64(json.dumps({"alg":"HS256","typ":"JWT"}).encode())
    payload=_b64(json.dumps({"sub":str(user_id),"exp":int(time.time())+7*24*3600}).encode())
    sig=_b64(hmac.new(JWT_SECRET.encode(),f"{header}.{payload}".encode(),hashlib.sha256).digest())
    return f"{header}.{payload}.{sig}"
def decode_token(token:str):
    try:
        header,payload,sig=token.split(".")
        expected=_b64(hmac.new(JWT_SECRET.encode(),f"{header}.{payload}".encode(),hashlib.sha256).digest())
        if not hmac.compare_digest(sig,expected): return None
        data=json.loads(base64.urlsafe_b64decode(payload+"="*(-len(payload)%4)))
        if data.get("exp",0)<time.time(): return None
        return int(data["sub"])
    except Exception: return None
