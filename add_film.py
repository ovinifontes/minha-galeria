#!/usr/bin/env python3
"""Add a film to the gallery.

    python3 add_film.py <film.mp4 | film folder> --title "Título" --style "Estilo" [--description "..."]

Copies the video to films/<slug>.mp4, grabs a poster frame with ffmpeg, reads the duration with ffprobe
and appends an entry to films.json. Given a folder (e.g. a lemo-opuscar films/<name>/), the largest .mp4 in it is used.
"""
import argparse, json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 95 * 1024 * 1024  # GitHub refuses files over 100 MB


def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-') or 'filme'


def main():
    ap = argparse.ArgumentParser(description='Adiciona um filme à galeria.')
    ap.add_argument('source', help='arquivo .mp4 ou pasta do filme')
    ap.add_argument('--title', required=True)
    ap.add_argument('--style', required=True, help='nome do estilo, ex.: "Aquarela"')
    ap.add_argument('--description', default='')
    a = ap.parse_args()

    src = Path(a.source).expanduser()
    if src.is_dir():
        mp4s = sorted(src.rglob('*.mp4'), key=lambda p: p.stat().st_size, reverse=True)
        if not mp4s: sys.exit(f'Nenhum .mp4 em {src}')
        src = mp4s[0]
    if not src.is_file(): sys.exit(f'Arquivo não encontrado: {src}')
    if src.stat().st_size > LIMIT:
        sys.exit(f'{src.name} tem {src.stat().st_size // 2**20} MB; o GitHub aceita até 100 MB por arquivo. Reduza o vídeo antes.')

    films = json.loads((HERE / 'films.json').read_text(encoding='utf-8'))
    slug, used = slugify(a.title), {f['slug'] for f in films}
    base, n = slug, 2
    while slug in used: slug, n = f'{base}-{n}', n + 1

    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(src)],
                               capture_output=True, text=True, check=True).stdout)
    (HERE / 'films').mkdir(exist_ok=True)
    video, poster = f'films/{slug}.mp4', f'films/{slug}.jpg'
    shutil.copyfile(src, HERE / video)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{dur / 3:.2f}', '-i', str(src), '-frames:v', '1',
                    '-vf', 'scale=1280:-2', '-q:v', '3', str(HERE / poster)], check=True)

    films.append({'slug': slug, 'title': a.title, 'style': a.style, 'description': a.description,
                  'duration': round(dur, 1), 'video': video, 'poster': poster})
    (HERE / 'films.json').write_text(json.dumps(films, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'✓ "{a.title}" adicionado ({video}, {dur:.0f}s). Agora: git add -A && git commit -m "Novo filme" && git push')


if __name__ == '__main__':
    main()
