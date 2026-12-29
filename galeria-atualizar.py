# -*- coding: utf-8 -*-
"""Atualiza a galeria do site (galeria.html) a partir das fotos que estão nas pastas.

COMO USAR (resumo)
  1. Ponha as imagens (PNG, JPG, WEBP) numa pasta de  public\\assets\\galeria\\
     Pastas já existentes: site, faturacao, equipamentos, programa.
     Pode criar uma pasta nova (ex.: "montagens"): passa a ser uma secção nova.
  2. (Opcional) legendas: ficheiro  legendas.txt  dentro dessa pasta, uma linha por imagem:
        nome-da-imagem.png | Legenda em português | Bildtitel auf Deutsch | English caption | Leyenda en español
     Sem legenda, usa-se o nome do ficheiro (hífens viram espaços).
  3. Duplo clique em  "Atualizar galeria.bat"  (ou:  python galeria-atualizar.py)
  4. Na Orange Pi:  bash publicar.sh "fotos novas na galeria"

Cuidado: nada de nomes, moradas, e-mails, IBAN ou números de clientes nas imagens.
Pastas ou ficheiros que começam por _ são ignorados (use _ para esconder uma imagem).
"""
import html, re, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PUBLIC = AQUI / "public"
GAL = PUBLIC / "assets" / "galeria"
PAGINA = PUBLIC / "galeria.html"
EXT = {".png", ".jpg", ".jpeg", ".webp"}

# Secções conhecidas: pasta -> (ordem, PT, DE, EN, ES). Pastas novas ficam no fim, com o nome da pasta como título.
SECCOES = {
    "site":         (1, "O site", "Die Website", "The website", "El sitio web"),
    "faturacao":    (2, "Programa de faturação", "Programm für Rechnungen", "Invoicing program", "Programa de facturación"),
    "equipamentos": (3, "Equipamentos (portáteis ReBoot)", "Geräte (ReBoot-Laptops)", "Equipment (ReBoot laptops)", "Equipos (portátiles ReBoot)"),
    "programa":     (4, "Programa de trabalho da BlueMaia", "Das Arbeitsprogramm von BlueMaia", "The BlueMaia work program", "El programa de trabajo de BlueMaia"),
    "outros-sites": (5, "Outros sites que fiz", "Weitere Websites von mir", "Other websites I made", "Otros sitios web que hice"),
}

try:
    from PIL import Image
except ImportError:
    print("A instalar o Pillow (só uma vez) ...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "pillow"], check=True)
        from PIL import Image
    except Exception:
        Image = None
        print("AVISO: sem o Pillow não consigo reduzir as imagens. Vão ser usadas como estão (mais pesadas).")


def esc(s):
    return html.escape(s, quote=True)


def versao(src, destino, largura):
    """Cria uma cópia JPG reduzida (se faltar ou se a imagem original for mais recente)."""
    if Image is None:
        return src
    if destino.exists() and destino.stat().st_mtime >= src.stat().st_mtime:
        return destino
    destino.parent.mkdir(exist_ok=True)
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        fundo = Image.new("RGB", im.size, (255, 255, 255))
        im = im.convert("RGBA")
        fundo.paste(im, mask=im.split()[-1])
        im = fundo
    else:
        im = im.convert("RGB")
    if im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    im.save(destino, "JPEG", quality=85, optimize=True)
    return destino


def legendas(pasta):
    r = {}
    f = pasta / "legendas.txt"
    if f.exists():
        for linha in f.read_text(encoding="utf-8-sig").splitlines():
            p = [x.strip() for x in linha.split("|")]
            if len(p) >= 2 and p[0] and not p[0].startswith("#"):
                pt = p[1]
                r[p[0].lower()] = [pt] + [p[i] if i < len(p) and p[i] else pt for i in (2, 3, 4)]
    return r


def tri(txt):
    return "".join('<span lang="%s">%s</span>' % (l, esc(t)) for l, t in zip(("pt", "de", "en", "es"), txt))


def url(p):
    return "/" + "/".join(p.relative_to(PUBLIC).parts).replace(" ", "%20")


def main():
    if not PAGINA.exists():
        sys.exit("Não encontro " + str(PAGINA))
    pastas = sorted((p for p in GAL.iterdir() if p.is_dir() and not p.name.startswith("_")),
                    key=lambda p: (SECCOES.get(p.name.lower(), (99,))[0], p.name.lower()))
    blocos, total = [], 0
    for pasta in pastas:
        imgs = sorted(f for f in pasta.iterdir() if f.is_file() and f.suffix.lower() in EXT and not f.name.startswith("_"))
        if not imgs:
            continue
        leg = legendas(pasta)
        ordem = list(leg)  # a ordem do legendas.txt manda; as restantes vêm a seguir, por nome
        imgs.sort(key=lambda f: (ordem.index(f.name.lower()) if f.name.lower() in ordem else 999, f.name.lower()))
        figs = []
        for f in imgs:
            mini = versao(f, pasta / "_t" / (f.stem + ".jpg"), 640)
            grande = versao(f, pasta / "_g" / (f.stem + ".jpg"), 1800)
            c = leg.get(f.name.lower()) or [f.stem.replace("-", " ").replace("_", " ")] * 4
            figs.append('<figure class="gal-i"><a href="%s" class="gal-a"><img src="%s" alt="%s" loading="lazy"></a><figcaption>%s</figcaption></figure>'
                        % (url(grande), url(mini), esc(c[0]), tri(c)))
            total += 1
        s = SECCOES.get(pasta.name.lower())
        titulo = list(s[1:]) if s else [pasta.name.replace("-", " ").replace("_", " ").capitalize()] * 4
        blocos.append('<section class="gal-sec"><h3>%s</h3><div class="gal">%s</div></section>' % (tri(titulo), "".join(figs)))
    novo = "<!--gal:start-->\n" + "\n".join(blocos) + "\n<!--gal:end-->"
    t = PAGINA.read_text(encoding="utf-8")
    t2 = re.sub(r"<!--gal:start-->.*?<!--gal:end-->", lambda m: novo, t, flags=re.S)
    if t2 == t and novo not in t:
        sys.exit("Não encontrei o bloco <!--gal:start--> em galeria.html")
    PAGINA.write_text(t2, encoding="utf-8")
    print("Galeria atualizada: %d imagens em %d secções." % (total, len(blocos)))
    print("Agora, na Orange Pi:  bash publicar.sh \"fotos novas na galeria\"")


main()
