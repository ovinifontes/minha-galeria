# Minha Galeria

Site estático (GitHub Pages) com os filmes animados que eu faço.

- `site.json`: título, subtítulo e rodapé do site.
- `films.json`: a lista de filmes (preenchida pelo `add_film.py`).
- `films/`: os vídeos e os pôsteres.

## Adicionar um filme

```bash
python3 add_film.py ~/caminho/do/filme.mp4 --title "Título" --style "Estilo" --description "Opcional"
git add -A && git commit -m "Novo filme" && git push
```

O comando aceita um arquivo `.mp4` ou uma pasta (usa o maior `.mp4` que encontrar). Cada vídeo precisa ter menos de 100 MB, e o site inteiro menos de 1 GB.

## Ver no computador

```bash
python3 -m http.server 8000
```

Depois abra http://localhost:8000
