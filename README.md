# Segurança Murillo

Site de apresentação do Murillo, segurança pessoal, de artistas e de eventos em São Paulo - SP.

Página única em HTML, CSS e JavaScript, sem framework. Os pedidos de orçamento vão direto para o WhatsApp.

## Pastas

- `site/`: site pronto para publicar. **É esta pasta que vai para a hospedagem.** É gerada pelo build: não edite à mão.
- `src/`: onde se edita o site.
  - `dados.json`: contatos, artistas, fotos e textos alternativos.
  - `index.html`: modelo da página.
  - `estilo.css` e `script.js`.
  - `fontes/`: Sofia Sans, licença OFL.
- `tools/build.py`: gera `site/` a partir de `src/` e de `assets/images/`.
- `assets/images/`: fotos originais usadas pelo site.

## Como gerar o site

Requer Python 3 com Pillow (`pip install pillow`).

```bash
python tools/build.py
```

## Hospedagem

Qualquer hospedagem de site estático serve (GitHub Pages, Netlify, Vercel, Cloudflare Pages), publicando o conteúdo de `site/`.

Quando o domínio estiver definido, preencha `site_url` em `src/dados.json` e rode o build de novo. Isso gera canonical, sitemap e os endereços absolutos que o WhatsApp usa na prévia do link.

## Direitos

As fotos, os nomes e os textos são do Murillo e não podem ser reutilizados. As fontes Sofia Sans seguem a licença OFL (`src/fontes/OFL.txt`).
