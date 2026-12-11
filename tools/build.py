"""Gera o site do Murillo na pasta site/.

Uso (PowerShell):
  & "$env:LOCALAPPDATA\\Programs\\Python\\Python313\\python.exe" tools\\build.py

Lê src/dados.json, src/index.html, src/estilo.css, src/script.js e as fotos de
assets/images (que não são alteradas). Tudo em site/ é gerado: não edite lá.
"""
import hashlib
import html
import io
import json
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlparse

from PIL import Image, ImageCms, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
SRC = RAIZ / "src"
FOTOS = RAIZ / "assets" / "images"
SAIDA = RAIZ / "site"
MARCA = SAIDA / ".gerado-pelo-build"
PREVIA = RAIZ / "previa" / "index.html"
GOOGLE_FONTS = "https://fonts.googleapis.com/css2?family=Sofia+Sans:wght@400..700&family=Sofia+Sans+Extra+Condensed:wght@600..900&display=swap"


def escrever(caminho, texto):
    caminho.write_text(texto, encoding="utf-8", newline="\n")


def escrever_previa(pagina):
    """Versão do index.html para a prévia no claude.ai: lá os arquivos de fonte não são
    publicados, então as mesmas fontes vêm do Google Fonts. O site real não usa isto."""
    previa = re.sub(r'<link rel="preload" href="fontes/[^>]+>\n', "", pagina)
    previa, n = re.subn(
        r'(<link rel="stylesheet" href="css/estilo\.css[^"]*">)',
        r"\1\n<!-- prévia: as fontes vêm do Google Fonts (no site real ficam na pasta fontes/) -->\n"
        f'<link rel="stylesheet" href="{GOOGLE_FONTS}">',
        previa,
    )
    if n != 1:
        sys.exit("Não achei o link do estilo.css no index.html para montar a prévia.")
    PREVIA.parent.mkdir(exist_ok=True)
    escrever(PREVIA, previa)


def versao(caminho):
    """Impressão curta do conteúdo: muda quando o arquivo muda e força o navegador a baixar de novo."""
    return hashlib.sha1(caminho.read_bytes()).hexdigest()[:10]


HTACCESS = """# Gerado por tools/build.py para a Hostinger (Apache/LiteSpeed). Não edite em site/.
# O HTTPS obrigatório fica no painel da Hostinger (Segurança > SSL > Forçar HTTPS).
Options -Indexes

# A Hostinger publica a branch hostinger com git clone, que deixa a pasta .git na pasta do site.
RedirectMatch 404 /\\.git
DirectoryIndex index.html

<IfModule mod_mime.c>
  AddType image/webp .webp
  AddType font/woff2 .woff2
  AddType video/mp4 .mp4
  AddCharset utf-8 .html .css .js .txt .xml .svg
</IfModule>

<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript text/javascript text/plain application/xml image/svg+xml
</IfModule>

# css e js levam ?v=<impressão> no index.html, então podem ficar em cache por 1 ano.
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresDefault "access plus 1 hour"
  ExpiresByType text/html "access plus 0 seconds"
  ExpiresByType text/css "access plus 1 year"
  ExpiresByType application/javascript "access plus 1 year"
  ExpiresByType text/javascript "access plus 1 year"
  ExpiresByType font/woff2 "access plus 1 year"
  ExpiresByType image/webp "access plus 1 month"
  ExpiresByType image/jpeg "access plus 1 month"
  ExpiresByType image/png "access plus 1 month"
  ExpiresByType image/svg+xml "access plus 1 month"
  ExpiresByType video/mp4 "access plus 1 month"
</IfModule>

<IfModule mod_headers.c>
  Header always set X-Content-Type-Options "nosniff"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set X-Frame-Options "SAMEORIGIN"
  Header always set Permissions-Policy "camera=(), microphone=(), geolocation=()"
</IfModule>
"""

def htaccess(dados):
    """O .htaccess da Hostinger. Com domínio próprio em site_url, quem chegar por outro endereço vai
    para o oficial com 301. A Hostinger costuma pôr a pasta do subdomínio dentro da pasta do domínio
    principal, e o site também abriria em dominio-principal/pasta/ (conteúdo duplicado para o Google)."""
    url = urlparse(dados.get("site_url", "").strip())
    host = url.hostname or ""
    if not host or host.endswith("github.io") or url.path not in ("", "/"):
        return HTACCESS
    return HTACCESS + (
        "\n# Endereço oficial (site_url): quem chegar por outro, como dominio-principal/pasta/, vai para ele com 301.\n"
        "<IfModule mod_rewrite.c>\n"
        "  RewriteEngine On\n"
        f"  RewriteCond %{{HTTP_HOST}} !^{re.escape(host)}(:[0-9]+)?$ [NC]\n"
        f"  RewriteRule ^(.*)$ https://{host}/$1 [R=301,L]\n"
        "</IfModule>\n"
    )


TERNO = (23, 27, 30)
CAMISA = (243, 242, 238)
NEVOA = (169, 176, 180)

SERVICOS = [
    "Segurança para festas particulares",
    "Segurança para eventos corporativos",
    "Segurança em shows, camarotes e camarins",
    "Proteção e acompanhamento de artistas e personalidades",
    "Segurança pessoal e deslocamentos com motorista habilitado",
]


def esc(texto):
    return html.escape(str(texto), quote=True)


def achar(nome):
    """Acha a foto em assets/images mesmo se o acento do nome estiver gravado de outro jeito (NFC/NFD)."""
    caminho = FOTOS / nome
    if caminho.exists():
        return caminho
    alvo = unicodedata.normalize("NFC", nome)
    for p in FOTOS.iterdir():
        if unicodedata.normalize("NFC", p.name) == alvo:
            return p
    sys.exit(f"Foto não encontrada em assets/images: {nome!r}. Confira o nome em src/dados.json.")


def slug(texto):
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")


def abrir(nome):
    im = Image.open(achar(nome))
    icc = im.info.get("icc_profile")
    im = im.convert("RGB")
    if icc:
        try:
            origem = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            im = ImageCms.profileToProfile(im, origem, ImageCms.createProfile("sRGB"), outputMode="RGB")
        except Exception:
            pass
    return im


def salvar(im, nome):
    destino = SAIDA / "img" / nome
    im.save(destino, "WEBP", quality=78, method=6)
    return f"img/{nome}", im.width, im.height


def larguras_validas(larguras, maximo):
    vistas = sorted({min(w, maximo) for w in larguras})
    return vistas


def variantes(arquivo, base, larguras):
    im = abrir(arquivo)
    saida = []
    for w in larguras_validas(larguras, im.width):
        h = round(im.height * w / im.width)
        copia = im if w == im.width else im.resize((w, h), Image.LANCZOS)
        saida.append(salvar(copia, f"{base}-{w}.webp"))
    return saida


def recortar(im, razao, foco, zoom=1.0):
    """Recorta na proporção pedida em volta do ponto de foco; zoom > 1 aproxima."""
    w, h = im.size
    fx, fy = foco
    if w / h > razao:
        ch = h / max(zoom, 1)
        cw = ch * razao
    else:
        cw = w / max(zoom, 1)
        ch = cw / razao
    cw, ch = round(cw), round(ch)
    x0 = min(max(round(fx * w - cw / 2), 0), w - cw)
    y0 = min(max(round(fy * h - ch / 2), 0), h - ch)
    return im.crop((x0, y0, x0 + cw, y0 + ch))


def miniaturas(arquivo, base, razao, foco, larguras, zoom=1.0):
    im = recortar(abrir(arquivo), razao, foco, zoom)
    saida = []
    for w in larguras_validas(larguras, im.width):
        h = round(w / razao)
        saida.append(salvar(im.resize((w, h), Image.LANCZOS), f"{base}-{w}.webp"))
    return saida


def ampliada(arquivo, base, lado=1600):
    im = abrir(arquivo)
    escala = min(1, lado / max(im.size))
    if escala < 1:
        im = im.resize((round(im.width * escala), round(im.height * escala)), Image.LANCZOS)
    return salvar(im, f"{base}-grande.webp")


def srcset(itens):
    return ", ".join(f"{p} {w}w" for p, w, _ in itens)


def telefone_internacional(digitos):
    d = re.sub(r"\D", "", digitos)
    if len(d) == 13 and d.startswith("55"):
        return f"+55 {d[2:4]} {d[4:9]}-{d[9:]}"
    return "+" + d


def nome_completo(dados):
    return f'{dados["nome"]} {dados.get("sobrenome", "")}'.strip()


def lista_famosos(dados):
    """Normaliza a lista: aceita só o nome (texto) ou o objeto com nome, descrição e foto."""
    saida = []
    for f in dados.get("famosos", []):
        if isinstance(f, str):
            f = {"nome": f}
        if str(f.get("nome", "")).strip():
            saida.append(f)
    return saida


def nomes_em_frase(nomes):
    return nomes[0] if len(nomes) == 1 else ", ".join(nomes[:-1]) + " e " + nomes[-1]


def faq_artistas(dados):
    nomes = [f["nome"] for f in lista_famosos(dados)]
    if nomes:
        return (
            f"Sim. Já acompanhei {esc(nomes_em_frase(nomes))}. "
            "As fotos com cada um estão na seção de artistas desta página."
        )
    return "Sim. Tenho experiência em shows, camarins e bastidores e no acompanhamento de artistas e personalidades."


def bloco_famosos(dados):
    famosos = lista_famosos(dados)
    if famosos:
        partes = []
        com_foto = [f for f in famosos if f.get("arquivo")]
        so_nome = [f for f in famosos if not f.get("arquivo")]
        if com_foto:
            itens = []
            for f in com_foto:
                base = f"murillo-com-{slug(f['nome'])}"
                mini = miniaturas(f["arquivo"], base, 4 / 5, f.get("foco", [0.5, 0.4]), [480, 800], f.get("zoom", 1))
                grande, gw, gh = ampliada(f["arquivo"], base)
                p0, w0, h0 = mini[0]
                alt = f.get("alt") or f"Murillo com {f['nome']}"
                papel = f'<span class="papel">{esc(f["descricao"])}</span>' if f.get("descricao") else ""
                itens.append(
                    f'        <li><figure><a href="{grande}" data-w="{gw}" data-h="{gh}">'
                    f'<img src="{p0}" srcset="{srcset(mini)}" sizes="(min-width: 1100px) 400px, (min-width: 700px) 31vw, 47vw" '
                    f'width="{w0}" height="{h0}" alt="{esc(alt)}" loading="lazy" decoding="async"></a>'
                    f'<figcaption><strong class="artista">{esc(f["nome"])}</strong>{papel}</figcaption></figure></li>'
                )
            partes.append('      <ul class="elenco" id="elenco">\n' + "\n".join(itens) + "\n      </ul>")
        if so_nome:
            itens = "\n".join(f'        <li>{esc(f["nome"])}</li>' for f in so_nome)
            partes.append(f'      <ul class="lineup">\n{itens}\n      </ul>')
        return "\n".join(partes)
    vagas = int(dados.get("vagas_previa", 6))
    itens = "\n".join("        <li>Nome do artista</li>" for _ in range(vagas))
    return (
        '      <p class="nota-pendente">Prévia: os nomes entram aqui quando o Murillo enviar a lista.</p>\n'
        f'      <ul class="lineup pendente" aria-label="Espaços reservados para os nomes">\n{itens}\n      </ul>'
    )


VIDEOS_SRC = SRC / "videos"


def lista_videos(dados):
    """Vídeos já preparados por tools/videos.py (src/videos), com duração e tamanho."""
    if not dados.get("videos"):
        return []
    info_arq = VIDEOS_SRC / "info.json"
    if not info_arq.exists():
        sys.exit("Há vídeos em src/dados.json, mas src/videos/info.json não existe. Rode tools/videos.py antes.")
    info = json.loads(info_arq.read_text(encoding="utf-8"))
    saida = []
    for v in dados["videos"]:
        base = f"murillo-com-{slug(v['nome'])}"
        if base not in info or not (VIDEOS_SRC / f"{base}.mp4").exists():
            sys.exit(f"O vídeo {base} não foi preparado. Rode tools/videos.py.")
        saida.append({**v, "base": base, **info[base]})
    return saida


def minutos(segundos):
    s = round(segundos)
    return f"{s // 60}:{s % 60:02d}"


def bloco_videos(dados):
    videos = lista_videos(dados)
    if not videos:
        return ""
    itens = []
    for v in videos:
        mp4 = f"video/{v['base']}.mp4"
        capa = f"video/{v['base']}-capa.webp"
        rotulo = v["nome"] + (f", {v['descricao'].lower()}" if v.get("descricao") else "")
        papel = f'<span class="papel">{esc(v["descricao"])}</span>' if v.get("descricao") else ""
        itens.append(
            f'          <li><a class="video-item" href="{mp4}" data-tipo="video" data-poster="{capa}" data-w="{v["largura"]}" data-h="{v["altura"]}" '
            f'aria-label="{esc(f"Assistir ao vídeo com {rotulo} ({round(v["duracao"])} segundos)")}">'
            f'<img src="{capa}" width="{v["largura"]}" height="{v["altura"]}" alt="{esc(v["alt"])}" loading="lazy" decoding="async">'
            f'<span class="play" aria-hidden="true"><svg><use href="#i-play"/></svg></span>'
            f'<span class="duracao" aria-hidden="true">{minutos(v["duracao"])}</span></a>'
            f'<p class="video-nome"><strong class="artista">{esc(v["nome"])}</strong>{papel}</p></li>'
        )
    return (
        '      <div class="videos-bloco">\n'
        '        <h3>Em vídeo</h3>\n'
        '        <p>Momentos de trabalho, gravados por quem estava lá.</p>\n'
        '        <ul class="videos" id="lista-videos">\n' + "\n".join(itens) + "\n        </ul>\n"
        "      </div>"
    )


def bloco_galeria(dados):
    linhas = []
    visiveis = int(dados.get("galeria_visiveis_no_celular", 12))
    for i, foto in enumerate(dados["galeria"]):
        largo = bool(foto.get("largo"))
        zoom = foto.get("zoom", 1)
        if largo:
            mini = miniaturas(foto["arquivo"], foto["nome"], 8 / 5, foto["foco"], [800, 1200], zoom)
            sizes = "(min-width: 1100px) 610px, (min-width: 700px) 63vw, 94vw"
        else:
            mini = miniaturas(foto["arquivo"], foto["nome"], 4 / 5, foto["foco"], [480, 800], zoom)
            sizes = "(min-width: 1100px) 300px, (min-width: 700px) 31vw, 47vw"
        grande, gw, gh = ampliada(foto["arquivo"], foto["nome"])
        classes = [c for c, ok in (("largo", largo), ("extra", i >= visiveis)) if ok]
        cls = f' class="{" ".join(classes)}"' if classes else ""
        p0, w0, h0 = mini[0]
        linhas.append(
            f'        <li{cls}><a href="{grande}" data-w="{gw}" data-h="{gh}">'
            f'<img src="{p0}" srcset="{srcset(mini)}" sizes="{sizes}" width="{w0}" height="{h0}" '
            f'alt="{esc(foto["alt"])}" loading="lazy" decoding="async"></a></li>'
        )
    return "\n".join(linhas)


def jsonld(dados, url_hero):
    base = dados.get("site_url", "").strip()
    u = (lambda p: base + p) if base else (lambda p: p)
    endereco = {"@type": "PostalAddress", "addressLocality": dados["cidade"], "addressRegion": dados["uf"], "addressCountry": "BR"}
    tel = telefone_internacional(dados["whatsapp"])
    pessoa = {
        "@type": "Person",
        "@id": u("#murillo"),
        "name": nome_completo(dados),
        "givenName": dados["nome"],
        "jobTitle": dados["funcao"],
        "description": "Segurança com experiência em eventos de alto padrão, shows, camarins e bastidores, e no acompanhamento de artistas e personalidades. Tem CNH e faz deslocamentos com o cliente.",
        "image": u(url_hero),
        "telephone": tel,
        "email": dados["email"],
        "address": endereco,
        "knowsLanguage": "pt-BR",
    }
    servico = {
        "@type": "ProfessionalService",
        "@id": u("#servico"),
        "name": dados.get("nome_site") or dados["nome"],
        "alternateName": f'{nome_completo(dados)}, segurança pessoal e de eventos',
        "description": f'Segurança pessoal, de artistas e de eventos em {dados["cidade"]}: festas particulares, eventos corporativos, shows, camarotes, camarins e acompanhamento de artistas e personalidades.',
        "image": u(url_hero),
        "telephone": tel,
        "email": dados["email"],
        "address": endereco,
        "areaServed": {"@type": "City", "name": dados["cidade"]},
        "founder": {"@id": u("#murillo")},
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Serviços de segurança",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s}} for s in SERVICOS],
        },
    }
    if dados.get("sobrenome"):
        pessoa["familyName"] = dados["sobrenome"]
    grafo = [pessoa, servico]
    for v in lista_videos(dados):
        grafo.append({
            "@type": "VideoObject",
            "name": f"Murillo com {v['nome']}",
            "description": v["alt"],
            "thumbnailUrl": u(f"video/{v['base']}-capa.webp"),
            "contentUrl": u(f"video/{v['base']}.mp4"),
            "uploadDate": dados.get("videos_data", date.today().isoformat()),
            "duration": f"PT{round(v['duracao'])}S",
            "inLanguage": "pt-BR",
        })
    if base:
        pessoa["url"] = base
        servico["url"] = base
        grafo.append({"@type": "WebSite", "@id": u("#site"), "url": base, "name": servico["name"], "inLanguage": "pt-BR", "publisher": {"@id": u("#murillo")}})
    texto = json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False, indent=1)
    return texto.replace("</", "<\\/")


def imagem_compartilhamento(dados):
    fonte_nome = ImageFont.truetype(str(SRC / "fontes" / "sofia-sans-extra-condensed-800.ttf"), 210)
    fonte_txt = ImageFont.truetype(str(SRC / "fontes" / "sofia-sans-600.ttf"), 38)
    fonte_peq = ImageFont.truetype(str(SRC / "fontes" / "sofia-sans-600.ttf"), 30)
    tela = Image.new("RGB", (1200, 630), TERNO)
    foto = abrir(dados["hero"]["arquivo"])
    recorte = foto.crop((0, 40, foto.width, 40 + foto.width))  # quadrado do topo: rosto e peito
    recorte = recorte.resize((660, 660), Image.LANCZOS).crop((10, 0, 650, 630))
    mascara = Image.new("L", recorte.size, 255)
    desenho = ImageDraw.Draw(mascara)
    for x in range(240):
        desenho.line([(x, 0), (x, recorte.height)], fill=round(255 * (x / 240) ** 1.4))
    tela.paste(recorte, (560, 0), mascara)
    d = ImageDraw.Draw(tela)
    d.text((64, 300), dados["nome"], font=fonte_nome, fill=CAMISA, anchor="ls")
    d.text((68, 368), "Segurança pessoal, de artistas", font=fonte_txt, fill=CAMISA, anchor="ls")
    d.text((68, 416), f'e de eventos em {dados["cidade"]}', font=fonte_txt, fill=CAMISA, anchor="ls")
    d.text((68, 520), f'WhatsApp {dados["telefone_exibicao"]}', font=fonte_peq, fill=NEVOA, anchor="ls")
    tela.save(SAIDA / "og.jpg", "JPEG", quality=86, optimize=True, progressive=True)


def desenhar_icone(lado):
    """O "M" branco no grafite, desenhado direto no tamanho pedido (fica nítido)."""
    fonte = ImageFont.truetype(str(SRC / "fontes" / "sofia-sans-extra-condensed-800.ttf"), round(lado * 150 / 180))
    ic = Image.new("RGB", (lado, lado), TERNO)
    ImageDraw.Draw(ic).text((lado / 2, lado * 96 / 180), "M", font=fonte, fill=CAMISA, anchor="mm")
    return ic


def icones():
    ic = desenhar_icone(180)
    ic.save(SAIDA / "icone-180.png", optimize=True)
    ic.resize((32, 32), Image.LANCZOS).save(SAIDA / "icone-32.png", optimize=True)
    # para o Google: ele recomenda ícone quadrado maior que 48px, num formato da lista dele (PNG sim, SVG não)
    desenhar_icone(192).save(SAIDA / "icone-192.png", optimize=True)
    escrever(
        SAIDA / "favicon.svg",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect width="64" height="64" rx="12" fill="#171b1e"/>'
        '<path fill="#f3f2ee" d="M17 50V14h7.5L32 33.5 39.5 14H47v36h-6.5V27.5L34.6 43h-5.2L23.5 27.5V50z"/>'
        "</svg>\n",
    )


def impressao_conteudo(pagina):
    """Impressão do conteúdo da página. Tira os ?v= do css/js: mudança só no visual não é conteúdo novo."""
    return hashlib.sha1(re.sub(r"\?v=[0-9a-f]+", "", pagina).encode("utf-8")).hexdigest()[:12]


def estado_sitemap():
    """Impressão e data guardadas no sitemap atual. Lido antes de o build esvaziar a pasta site/."""
    arq = SAIDA / "sitemap.xml"
    if not arq.exists():
        return None, None
    texto = arq.read_text(encoding="utf-8")
    imp = re.search(r"impressão do conteúdo: ([0-9a-f]+)", texto)
    data = re.search(r"<lastmod>([^<]+)</lastmod>", texto)
    return (imp.group(1) if imp else None), (data.group(1) if data else None)


def textos_para_robos(dados, pagina, anterior):
    base = dados.get("site_url", "").strip()
    robots = "User-agent: *\nAllow: /\n"
    if base:
        robots += f"\nSitemap: {base}sitemap.xml\n"
        # o Google só confia no lastmod se ele for fiel: a data muda quando o conteúdo muda, não a cada build
        imp = impressao_conteudo(pagina)
        imp_ant, data_ant = anterior
        lastmod = data_ant if (imp == imp_ant and data_ant) else date.today().isoformat()
        escrever(
            SAIDA / "sitemap.xml",
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f"<!-- Gerado por tools/build.py. O lastmod só muda quando muda a impressão do conteúdo: {imp} -->\n"
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"  <url><loc>{esc(base)}</loc><lastmod>{lastmod}</lastmod></url>\n"
            "</urlset>\n",
        )
    escrever(SAIDA / "robots.txt", robots)
    pagina = base or "index.html"
    famosos = lista_famosos(dados)
    artistas = (
        "\n## Artistas e personalidades já acompanhados\n"
        + "".join(f'- {f["nome"]}' + (f' ({f["descricao"][:1].lower()}{f["descricao"][1:]})' if f.get("descricao") else "") + "\n" for f in famosos)
        if famosos
        else ""
    )
    llms = (
        f'# {dados.get("nome_site") or dados["nome"]}: segurança pessoal e de eventos em {dados["cidade"]}\n\n'
        f'> {nome_completo(dados)} é segurança pessoal, de artistas e de eventos de alto padrão em {dados["cidade"]} - {dados["uf"]}. '
        "Atende festas particulares, eventos corporativos, shows, camarotes e camarins, e faz proteção e acompanhamento de artistas e personalidades. "
        f'Tem CNH e faz deslocamentos com o cliente. Orçamentos pelo WhatsApp {dados["telefone_exibicao"]}.\n\n'
        "## Contato\n"
        f'- WhatsApp: https://wa.me/{dados["whatsapp"]} ({dados["telefone_exibicao"]})\n'
        f'- E-mail: {dados["email"]}\n'
        f'- Cidade: {dados["cidade"]} - {dados["uf"]}\n\n'
        "## Serviços\n" + "".join(f"- {s}\n" for s in SERVICOS) + artistas +
        "\n## Página\n"
        f"- [Página principal]({pagina}): apresentação, serviços, artistas atendidos, fotos, perguntas frequentes e pedido de orçamento\n"
    )
    escrever(SAIDA / "llms.txt", llms)


def main():
    dados = json.loads((SRC / "dados.json").read_text(encoding="utf-8"))
    sitemap_anterior = estado_sitemap()
    if SAIDA.exists():
        conteudo = list(SAIDA.iterdir())
        if conteudo and not MARCA.exists():
            sys.exit(f"A pasta {SAIDA} tem arquivos que não foram criados por este build. Nada foi apagado.")
        # apaga só os arquivos antigos e mantém as pastas: a pasta pode estar aberta
        # no Explorer, num servidor local ou presa um instante pela sincronização do OneDrive
        for arquivo in [p for p in SAIDA.rglob("*") if p.is_file() and p != MARCA]:
            for tentativa in range(6):
                try:
                    arquivo.unlink()
                    break
                except PermissionError:
                    if tentativa == 5:
                        raise
                    time.sleep(0.5)
    for sub in ("img", "css", "js", "fontes"):
        (SAIDA / sub).mkdir(parents=True, exist_ok=True)
    escrever(MARCA, "Pasta gerada por tools/build.py. Edite src/ e rode o build de novo.\n")

    hero = variantes(dados["hero"]["arquivo"], dados["hero"]["nome"], dados["hero"]["larguras"])
    sobre = variantes(dados["sobre"]["arquivo"], dados["sobre"]["nome"], dados["sobre"]["larguras"])
    fim = variantes(dados["fim"]["arquivo"], dados["fim"]["nome"], dados["fim"]["larguras"])

    base = dados.get("site_url", "").strip()
    wa_link = f'https://wa.me/{dados["whatsapp"]}?text=' + quote(dados["mensagem_padrao"], safe="")
    head_urls = (
        f'<link rel="canonical" href="{esc(base)}">\n<meta property="og:url" content="{esc(base)}">'
        if base
        else "<!-- canonical e og:url entram quando site_url for preenchido em src/dados.json -->"
    )
    trocas = {
        "HEAD_URLS": head_urls,
        "OG_IMAGEM": esc((base or "") + "og.jpg"),
        "NOME": esc(dados["nome"]),
        "NOME_COMPLETO": esc(nome_completo(dados)),
        "NOME_SITE": esc(dados.get("nome_site") or dados["nome"]),
        "DEV_NOME": esc(dados["dev"]["nome"]),
        "DEV_URL": esc(dados["dev"]["url"]),
        "FUNCAO": esc(dados["funcao"]),
        "CIDADE": esc(dados["cidade"]),
        "UF": esc(dados["uf"]),
        "TEL_EXIBICAO": esc(dados["telefone_exibicao"]),
        "WA_NUMERO": esc(dados["whatsapp"]),
        "WA_LINK": esc(wa_link),
        "EMAIL": esc(dados["email"]),
        "MENSAGEM_PADRAO": esc(dados["mensagem_padrao"]),
        "HERO_SRC": hero[-1][0], "HERO_SRCSET": srcset(hero), "HERO_W": str(hero[-1][1]), "HERO_H": str(hero[-1][2]), "HERO_ALT": esc(dados["hero"]["alt"]),
        "SOBRE_SRC": sobre[0][0], "SOBRE_SRCSET": srcset(sobre), "SOBRE_W": str(sobre[-1][1]), "SOBRE_H": str(sobre[-1][2]), "SOBRE_ALT": esc(dados["sobre"]["alt"]),
        "FIM_SRC": fim[0][0], "FIM_SRCSET": srcset(fim), "FIM_W": str(fim[-1][1]), "FIM_H": str(fim[-1][2]), "FIM_ALT": esc(dados["fim"]["alt"]),
        "FAMOSOS": bloco_famosos(dados),
        "VIDEOS": bloco_videos(dados),
        "FAQ_ARTISTAS": faq_artistas(dados),
        "GALERIA": bloco_galeria(dados),
        "GALERIA_N": str(len(dados["galeria"])),
        "JSONLD": jsonld(dados, hero[-1][0]),
        "ANO": str(date.today().year),
        "V_CSS": versao(SRC / "estilo.css"),
        "V_JS": versao(SRC / "script.js"),
    }
    pagina = (SRC / "index.html").read_text(encoding="utf-8")
    for chave, valor in trocas.items():
        pagina = pagina.replace("{{" + chave + "}}", valor)
    sobra = re.findall(r"\{\{[A-Z_]+\}\}", pagina)
    if sobra:
        sys.exit(f"Marcadores sem valor no index.html: {sorted(set(sobra))}")
    escrever(SAIDA / "index.html", pagina)
    escrever_previa(pagina)

    shutil.copy2(SRC / "estilo.css", SAIDA / "css" / "estilo.css")
    shutil.copy2(SRC / "script.js", SAIDA / "js" / "script.js")
    for f in (SRC / "fontes").glob("*.woff2"):
        shutil.copy2(f, SAIDA / "fontes" / f.name)
    shutil.copy2(SRC / "fontes" / "OFL.txt", SAIDA / "fontes" / "OFL.txt")
    if lista_videos(dados):
        (SAIDA / "video").mkdir(exist_ok=True)
        for v in lista_videos(dados):
            for nome in (f"{v['base']}.mp4", f"{v['base']}-capa.webp"):
                shutil.copy2(VIDEOS_SRC / nome, SAIDA / "video" / nome)
    escrever(SAIDA / ".htaccess", htaccess(dados))

    imagem_compartilhamento(dados)
    icones()
    textos_para_robos(dados, pagina, sitemap_anterior)

    total = sum(p.stat().st_size for p in SAIDA.rglob("*") if p.is_file())
    fotos = list((SAIDA / "img").glob("*.webp"))
    print(f"site gerado em {SAIDA}")
    print(f"  {len(fotos)} imagens, {sum(p.stat().st_size for p in fotos) / 1024 / 1024:.1f} MB")
    print(f"  total: {total / 1024 / 1024:.1f} MB")
    if not base:
        print("  aviso: site_url vazio (sem canonical, sitemap e URLs absolutas)")
    if not dados.get("famosos"):
        print("  aviso: lista de famosos vazia (a seção mostra espaços de prévia)")
    avisar_fotos_ignoradas(dados)


def avisar_fotos_ignoradas(dados):
    """O repositório é público e o .gitignore só libera as fotos listadas. Avisa se o site
    passou a usar uma foto que o git vai ignorar (e que, portanto, não subiria)."""
    if not (RAIZ / ".git").exists():
        return
    usadas = [dados[k]["arquivo"] for k in ("hero", "sobre", "fim")]
    usadas += [f["arquivo"] for f in lista_famosos(dados) if f.get("arquivo")]
    usadas += [g["arquivo"] for g in dados["galeria"]]
    for nome in usadas:
        caminho = achar(nome).relative_to(RAIZ).as_posix()
        r = subprocess.run(["git", "check-ignore", "-q", "--", caminho], cwd=RAIZ)
        if r.returncode == 0:
            print(f'  aviso: {caminho} é usada pelo site, mas o .gitignore bloqueia. Acrescente "!{caminho}" no .gitignore.')


if __name__ == "__main__":
    main()
