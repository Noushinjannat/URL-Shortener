import hashlib
import qrcode

def generate_short_code(url):
    return hashlib.sha256(url.encode()).hexdigest()[:6]

def generate_qr(short_url):
    img = qrcode.make(short_url)
    path = f"qr_{short_url.split('/')[-1]}.png"
    img.save(path)
    return path
