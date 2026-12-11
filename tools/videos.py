"""Prepara os vídeos do site: comprime, corta, borra o que precisar e tira a capa.

Uso (PowerShell):
  & "$env:LOCALAPPDATA\\Programs\\Python\\Python313\\python.exe" tools\\videos.py

Lê a lista "videos" de src/dados.json e os originais de assets/videos (que não são
alterados nem vão para o GitHub). Grava em src/videos/: <nome>.mp4, <nome>-capa.webp
e info.json (duração e tamanho). Depois rode tools/build.py.
Requer o pacote imageio-ffmpeg (traz o FFmpeg).
"""
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
ORIGINAIS = RAIZ / "assets" / "videos"
DESTINO = RAIZ / "src" / "videos"
FF = imageio_ffmpeg.get_ffmpeg_exe()


def slug(texto):
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")


def achar(nome):
    caminho = ORIGINAIS / nome
    if caminho.exists():
        return caminho
    alvo = unicodedata.normalize("NFC", nome)
    for p in ORIGINAIS.iterdir():
        if unicodedata.normalize("NFC", p.name) == alvo:
            return p
    sys.exit(f"Vídeo não encontrado em assets/videos: {nome!r}")


def medir(caminho):
    saida = subprocess.run([FF, "-hide_banner", "-i", str(caminho)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", saida).groups()
    largura, altura = map(int, re.search(r"Video: .*?, (\d{2,5})x(\d{2,5})", saida).groups())
    return {"duracao": round(int(h) * 3600 + int(m) * 60 + float(s), 2), "largura": largura, "altura": altura}


def rodar(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"FFmpeg falhou:\n{r.stderr[-2000:]}")


def preparar(v):
    origem = achar(v["arquivo"])
    base = f"murillo-com-{slug(v['nome'])}"
    mp4 = DESTINO / f"{base}.mp4"
    filtros = []
    if v.get("borrar"):
        x, y, w, h = v["borrar"]
        filtros.append(f"delogo=x={x}:y={y}:w={w}:h={h}")
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(origem)]
    if v.get("fim"):
        cmd += ["-t", str(v["fim"])]
    cmd += ["-vf", ",".join(filtros) or "null"]
    if v.get("fim"):
        cmd += ["-af", f"afade=t=out:st={max(v['fim'] - 0.5, 0)}:d=0.5"]
    cmd += [
        "-c:v", "libx264", "-preset", "slow", "-crf", str(v.get("crf", 27)),
        "-profile:v", "main", "-level", "3.1", "-pix_fmt", "yuv420p", "-g", "60",
        "-c:a", "aac", "-b:a", "80k", "-ac", "2",
        "-movflags", "+faststart",
        "-map_metadata", "-1",
        str(mp4),
    ]
    rodar(cmd)

    # capa: um quadro do vídeo já tratado (com o borrão aplicado)
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "capa.png"
        rodar([FF, "-hide_banner", "-loglevel", "error", "-y", "-ss", str(v["capa"]), "-i", str(mp4), "-frames:v", "1", str(png)])
        with Image.open(png) as im:
            im.convert("RGB").save(DESTINO / f"{base}-capa.webp", "WEBP", quality=80, method=6)

    info = medir(mp4)
    info["bytes"] = mp4.stat().st_size
    info["original_bytes"] = origem.stat().st_size
    return base, info


def main():
    dados = json.loads((RAIZ / "src" / "dados.json").read_text(encoding="utf-8"))
    DESTINO.mkdir(exist_ok=True)
    info = {}
    for v in dados.get("videos", []):
        base, i = preparar(v)
        info[base] = i
        print(f"{base}: {i['original_bytes'] / 1e6:.1f} MB -> {i['bytes'] / 1e6:.1f} MB, {i['duracao']:.1f} s, {i['largura']}x{i['altura']}")
    (DESTINO / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
