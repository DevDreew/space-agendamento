# Tiles falsos no estilo OSM para gravar o vídeo sem acesso à internet.
# Ruas definidas em coordenadas globais de pixel, então continuam de um tile para o outro.
import io, random, functools
from PIL import Image, ImageDraw

def _linhas(z, eixo, ini, fim, passo):
    out = []
    k0 = ini // passo - 1
    for k in range(k0, fim // passo + 2):
        r = random.Random(z * 100003 + k * 7919 + eixo)
        pos = k * passo + r.randint(-passo // 3, passo // 3)
        larg = r.choice([5, 6, 8, 8, 12]) if passo >= 120 else 4
        out.append((pos, larg, r.random()))
    return out

@functools.lru_cache(maxsize=4096)
def tile(z, x, y):
    S = 256
    gx, gy = x * S, y * S
    im = Image.new('RGB', (S, S), (242, 239, 233))
    d = ImageDraw.Draw(im)
    passo = max(60, int(160 * 2 ** (z - 16)))
    # quarteirões: blocos levemente diferentes + praças
    for k in range(gx // passo - 1, (gx + S) // passo + 2):
        for j in range(gy // passo - 1, (gy + S) // passo + 2):
            r = random.Random(z * 31 + k * 977 + j * 131)
            x0, y0 = k * passo - gx, j * passo - gy
            if r.random() < 0.08:
                d.rectangle([x0 + 8, y0 + 8, x0 + passo - 8, y0 + passo - 8], fill=(205, 235, 176))
            elif r.random() < 0.5:
                d.rectangle([x0 + 10, y0 + 10, x0 + passo - 10, y0 + passo - 10], fill=(224, 219, 211))
    for pos, larg, q in _linhas(z, 1, gx, gx + S, passo):
        cor = (252, 214, 164) if q < 0.12 else (255, 255, 255)
        d.rectangle([pos - gx - larg - 1, 0, pos - gx + larg + 1, S], fill=(205, 200, 192))
        d.rectangle([pos - gx - larg, 0, pos - gx + larg, S], fill=cor)
    for pos, larg, q in _linhas(z, 2, gy, gy + S, passo):
        cor = (252, 214, 164) if q < 0.12 else (255, 255, 255)
        d.rectangle([0, pos - gy - larg - 1, S, pos - gy + larg + 1], fill=(205, 200, 192))
        d.rectangle([0, pos - gy - larg, S, pos - gy + larg], fill=cor)
    b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()

def responder(route, url):
    p = url.split('?')[0].rstrip('/').split('/')
    z, x, y = int(p[-3]), int(p[-2]), int(p[-1].split('.')[0])
    route.fulfill(body=tile(z, x, y), content_type='image/png')
