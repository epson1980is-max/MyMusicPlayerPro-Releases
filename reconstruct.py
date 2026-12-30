"""Reproduce the signed release APK from its public predecessor and a binary delta."""
from pathlib import Path
import lzma,hashlib,struct,io
def checked(path,sha):
    data=Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest()!=sha:raise ValueError("File mismatch: "+path)
    return data
old=checked("base.apk","8f5b2862b62b7532b63ad258009897b167f89f27598f406afc646fadf9bd1dff")
patch=io.BytesIO(lzma.decompress(checked("delta.xz","a13ad147f30b82815b7dc606c6423dfdaf7e22dd989383c2056fc8ffc72849f8")))
new=bytearray()
def integer():
    return struct.unpack("<I",patch.read(4))[0]
while mode:=patch.read(1):
    if mode==b'B':new+=patch.read(integer())
    elif mode in (b'C',b'D'):
        pos=integer()
        size=integer()
        buf=old[pos:pos+size]
        if mode==b'D':buf=bytes((a+b)&255 for a,b in zip(buf,patch.read(size)))
        new+=buf
    else:raise ValueError("Unexpected patch record")
if len(new)!=161110598 or hashlib.sha256(new).hexdigest()!='d3e9b006113fba21cc1114733e4a0d6872c6edd187df32c671679e2828ec9062':
    raise ValueError('Signed APK checksum mismatch')
Path("MyMusicPlayerPro-v1.5.7.apk").write_bytes(new)
print("The signed 1.5.7 release matches its original SHA-256.")
