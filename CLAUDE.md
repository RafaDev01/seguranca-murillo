# Projeto Murillo

Landing page que apresenta o trabalho do **Murillo** (com dois L) como **segurança pessoal, segurança de artistas e segurança de eventos de alto padrão**. O objetivo da página é passar confiança e gerar pedidos de orçamento pelo WhatsApp. A pasta se chama `Murilo` por engano, mas o nome certo dele, em todo o site, é **Murillo**.

**Situação (2026-12-11):** o site está pronto em `site/`, já com os 6 famosos e 3 vídeos. Fica em dois lugares:
- no GitHub Pages, em `https://rafadev01.github.io/seguranca-murillo/`, publicado automaticamente a cada envio para a `main`;
- numa prévia privada no claude.ai ("Site do Murillo", slug `f0695ee6-95de-4d19-81ab-ff8c3f203ff9`).

O conteúdo está todo confirmado. Falta ligar o endereço final, `murillo-seguranca.oseuprofissional.com.br`, na Hostinger (ver "Pendências").

## Conteúdo (fonte: `assets/curriculo.txt`)

O texto da página sai do `assets/curriculo.txt`. Ele é a fonte da verdade: não invente experiências, clientes, certificações, números ou depoimentos. Se faltar algo, pergunte.

- **Posicionamento:** Segurança Pessoal | Segurança de Artistas | Eventos de Alto Padrão
- **Slogan dele:** "Segurança com postura, presença e profissionalismo." (usado como assinatura na seção "sobre")
- **Sobre:** experiência em eventos de alto padrão, shows, camarins, bastidores e acompanhamento de artistas e personalidades; segurança pessoal, proteção e acompanhamento, com discrição, atenção aos detalhes e postura profissional.
- **Motorista:** tem CNH e faz deslocamentos e acompanhamento de clientes.
- **Serviços:** festas particulares, eventos corporativos, shows, camarotes, camarins, artistas e segurança pessoal.
- Nenhuma credencial entra sem confirmação ("vigilante", "credenciado", "curso de formação", CNV da Polícia Federal, "armado"), porque o currículo não cita nenhuma.

### Nome do site e crédito

- O nome do site é **"Segurança Murillo"** (`nome_site` em `src/dados.json`). Aparece:
  - no título da aba: "Segurança Murillo | Segurança pessoal e de eventos em SP";
  - no `og:site_name`, na marca do topo e do rodapé;
  - no JSON-LD (ProfessionalService e WebSite) e no título da prévia do claude.ai.
- O título grande da página continua sendo o nome dele, "Murillo".
- O nome completo, **Murillo Afonso** (`sobrenome` em `src/dados.json`, confirmado em 2026-12-11), aparece só no que o Google lê: a descrição da página, o JSON-LD (Person e `alternateName` do ProfessionalService) e o `llms.txt`. Na tela e nos textos fica só "Murillo" (decisão do usuário).
- Rodapé: "Site desenvolvido por RafaDev01", com o nome linkando para o LinkedIn do desenvolvedor (`dev` em `src/dados.json`). O desenvolvedor é o usuário.

### Contato (já no site, via `src/dados.json`)

| Campo | Valor |
|---|---|
| Nome | Murillo Afonso (com S) |
| WhatsApp | (11) 94511-9373 → `https://wa.me/5511945119373` |
| E-mail | murillo5225@hotmail.com.br (no currículo está `.bR`; use esta versão) |
| Cidade | São Paulo - SP (sem endereço de rua: segurança não divulga endereço) |

- **Sem Instagram:** o cliente não tem Instagram profissional. Não use Instagram no site: nem link, nem menção, nem `sameAs` no JSON-LD. O @ que aparece no `curriculo.txt` é pessoal. O contato é só WhatsApp e e-mail.

### Pessoas famosas atendidas

- Seção "Artistas e personalidades que já acompanhei", numa faixa bordô: um elenco de cartões com foto do Murillo com a pessoa, nome e descrição. **O Murillo autorizou citar os nomes.**
- Os nomes vieram do usuário, que renomeou as fotos em `assets/images` com o nome do famoso:

| Nome no site | Descrição | Foto do cartão | Outras fotos (na galeria) |
|---|---|---|---|
| Yuri Alberto | Jogador de futebol | `17_Jogador_de_futebol_Yuri_Alberto.webp` | |
| Pablo Marçal | Empresário e influenciador digital | `10_Empresario_e_influenciador_digital_Pablo_Marçal.webp` | |
| Geraldo Rufino | Empresário e palestrante motivacional | `20_..._Geraldo_Rufino.webp` | `18_...` (abraço), `19_...` (cumprimento) |
| Papi Coisa Linda | Integrante da CazéTV | `2_Integrante_da_caze_tv_PAPI_COISA_LINDA.webp` | |
| Jotape | Rapper | `1_Rapper_JOTAPE.webp` | |
| Big Mike | Rapper | `27_Rapper_Big_mike.webp` | |

- Nos nomes de arquivo do Geraldo Rufino há um espaço antes de `_Geraldo` ("motivacional _Geraldo"). Use o nome exato.
- `17_...Yuri_Alberto.webp` tem o mesmo conteúdo de `36.webp`, e `20_...Geraldo_Rufino.webp` o mesmo de `37.webp`: são cópias idênticas.
- A grafia exibida foi normalizada para "Jotape", "Papi Coisa Linda" e "Big Mike", porque nos arquivos estava em maiúsculas. O usuário confirmou essa grafia em 2026-12-11.
- A lista fica em `famosos` no `src/dados.json`: nome, descrição, foto, foco, zoom e texto alternativo. O build também cita os nomes na resposta "Você já trabalhou com artistas e famosos?" e no `llms.txt`.
- Com a lista vazia, a seção volta a mostrar espaços de prévia. Nunca publique o site real assim.
- Não invente nomes. Não identifique famosos pelo rosto nas fotos: só o usuário diz quem é quem. Os famosos de uma foto nunca se repetem na galeria.
- **Vídeos (no ar desde 2026-12-11):** bloco "Em vídeo" na faixa bordô, logo depois dos cartões:

| Nome no site | Descrição | Arquivo original (`assets/videos`) | Tratamento |
|---|---|---|---|
| Paula Teodoro | Advogada | `advogada_paula_teodoro.mp4` | |
| Anderson Prudente | Cerimonialista | `cerimonialista_Anderson_prudente.mp4` | final cortado (logo do Instagram) |
| DJ Jottaa | (sem descrição) | `DJ_JOTTAA.mp4` | @ do Instagram do Murillo borrado |

  - Na tela aparecem 3 capas em pé, com botão play e duração. Tocando na capa, o vídeo abre no visor e já começa a tocar. Ele pausa e para de baixar ao fechar ou ao trocar de vídeo.
  - As setas do visor passam só entre os vídeos. Em cima do vídeo, o arrastar e as setas do teclado ficam com a barra do próprio vídeo.
  - Os @ que aparecem nos vídeos do Anderson e da Paula são deles mesmos, os autores dos vídeos. O @ do Murillo nunca aparece.
  - Para incluir um vídeo novo:
    1. ponha o original em `assets/videos`;
    2. cadastre em `videos` no `src/dados.json`;
    3. rode `tools/videos.py`, que comprime para MP4 H.264 em `src/videos/` e gera a capa;
    4. rode `tools/build.py`.
  - O FFmpeg vem do `pip install imageio-ffmpeg`. `assets/videos/` fica fora do GitHub, pelo `.gitignore`.

## Estrutura

- `assets/curriculo.txt`: currículo, base dos textos. `assets/images/`: 40 fotos originais do projeto (WebP). **Não altere nada em `assets/`.**
  - Os originais em JPEG/HEIC/MP4 ficam em `Desktop\murilho`, fora do projeto. Não altere nem apague.
- `src/`: **onde se edita o site.**
  - `dados.json`: contatos, lista de famosos, fotos escolhidas (arquivo, nome, texto alternativo, ponto de foco do recorte) e `site_url`.
  - `index.html`: modelo da página, com marcadores `{{...}}` que o build preenche.
  - `estilo.css` (o plano visual está no comentário do topo), `script.js` (formulário do WhatsApp, botão flutuante do WhatsApp, galeria e visor de fotos).
  - `fontes/`: Sofia Sans e Sofia Sans Extra Condensed (woff2, licença OFL) e TTFs usados para gerar a imagem de compartilhamento.
- `tools/build.py`: gera tudo a partir de `src/` e `assets/images/`.
- `site/`: **gerado pelo build, não edite à mão.** É a pasta que vai para a hospedagem. O build esvazia os arquivos dela a cada execução (protegido pelo arquivo `.gerado-pelo-build`).
- `previa/index.html`: gerado pelo build. É a versão do `index.html` usada na prévia do claude.ai: lá os arquivos de fonte não são publicados, então as fontes vêm do Google Fonts.
- `.agents/product-marketing.md`: ficha do negócio para as skills de marketing (v1).

### GitHub (repositório público)

- Repositório: `https://github.com/RafaDev01/seguranca-murillo` (público), branch `main`.
- Commits com o nome `RafaDev01` e o e-mail noreply do GitHub, configurados só neste repositório. Não use o e-mail pessoal do usuário.
- O `.gitignore` bloqueia `.claude/`, `previa/` e `assets/curriculo.txt` (tem o Instagram pessoal).
- As fotos de `assets/images/` também ficam bloqueadas por padrão: só sobem as listadas com `!`. Ao usar uma foto nova no site, acrescente a linha dela. O build avisa se esquecer.
- Nunca libere documentos pessoais nem fotos que o site não usa.
- `site/` sobe junto (é o site pronto). O arquivo `site/.gerado-pelo-build` também precisa subir, porque o build usa ele para saber que pode limpar a pasta.

### Publicação (GitHub Pages)

- `.github/workflows/pages.yml` publica a pasta `site/` a cada envio para a `main`. Ele não roda o build: **rode `tools/build.py` antes de fazer o commit**.
- O GitHub precisa estar com Settings > Pages > Source = "GitHub Actions". O usuário fez essa configuração em 2026-12-10.
- **Não use "Deploy from a branch":** nesse modo o GitHub publica a raiz do repositório (aparece o README no lugar do site) por cima do workflow. Isso já aconteceu uma vez.
- Para saber se o site certo está no ar, abra o endereço e confira o título: tem que ser "Segurança Murillo | Segurança pessoal e de eventos em SP".
- Endereço: `https://rafadev01.github.io/seguranca-murillo/`, que está em `site_url` no `src/dados.json`. Por isso o build gera canonical, `og:url`, a imagem de compartilhamento com endereço completo e o sitemap.
- Se um dia houver domínio próprio:
  1. troque `site_url` e rode o build;
  2. crie `site/CNAME` com o domínio (pelo build, para não ser apagado);
  3. configure o domínio em Settings > Pages.
- Para conferir a publicação sem login: `https://api.github.com/repos/RafaDev01/seguranca-murillo/actions/runs`.
- O GitHub Pages é uma **prévia pública** até o site ir para a Hostinger (decisão do usuário).

### Hostinger (destino final)

O site vai para o servidor do usuário na Hostinger, com publicação automática pelo GitHub (decisão do usuário).

**Endereço final (decisão do usuário, 2026-12-11): `https://murillo-seguranca.oseuprofissional.com.br/`**
- O nome começa pelo profissional (`murillo-seguranca`), ao contrário do repositório e do github.io, que continuam `seguranca-murillo`. A primeira escolha era `seguranca-murillo.oseuprofissional.com.br`, trocada pelo usuário no mesmo dia. Não "corrija" um pelo outro.
- É um subdomínio do domínio do usuário, `oseuprofissional.com.br`, que vai ter vários profissionais. O Murillo é um deles.
- Com subdomínio, o Google mostra nos resultados o nome "Segurança Murillo" e o ícone dele. O `robots.txt` e o sitemap do build valem como estão.
- O domínio usa o DNS da Hostinger (`dns-parking.com`). Ao criar o subdomínio no hPanel, o registro de DNS é criado sozinho.
- Em 2026-12-11 o subdomínio ainda não existia. Por isso `site_url` continua no github.io: trocar antes quebraria a imagem de compartilhamento dos links do github.io.
- **Ordem para ligar:**
  1. o usuário cria o subdomínio e uma conta FTP só da pasta dele, ativa o SSL e cadastra os segredos e a `HOSTINGER_PASTA` no GitHub;
  2. troca-se `site_url` pelo endereço final;
  3. roda-se o build;
  4. faz-se o commit e o envio. O workflow publica na Hostinger, e é preciso conferir o endereço.
- O build põe no `.htaccess` um redirecionamento 301 para o endereço oficial. Ele vale só quando `site_url` é um domínio próprio. A Hostinger costuma pôr a pasta do subdomínio dentro da pasta do domínio principal, e sem o 301 o site também abriria em `oseuprofissional.com.br/murillo-seguranca/`.
- Depois de no ar:
  - criar uma propriedade "Domínio" para `oseuprofissional.com.br` no Search Console, com verificação por TXT no DNS do hPanel. Ela cobre todos os profissionais;
  - enviar o sitemap do subdomínio;
  - criar o Perfil de Empresa do Murillo apontando para o subdomínio.

- `.github/workflows/hostinger.yml` envia a pasta `site/` por FTP a cada envio para a `main`. Usa a ação `SamKirkland/FTP-Deploy-Action`, fixada pelo commit da v4.4.0 porque recebe a senha.
- **Fica inativo** até o usuário cadastrar no GitHub (Settings > Secrets and variables > Actions) os segredos `FTP_SERVIDOR`, `FTP_USUARIO` e `FTP_SENHA`. Nunca peça nem guarde a senha: é ele quem cadastra.
- **`HOSTINGER_PASTA` é obrigatória** e não tem padrão.
  - O envio falha se ela faltar, se não terminar com `/` ou se for a raiz de um domínio (qualquer caminho terminado em `public_html/`). A raiz poria a página do Murillo no lugar da página inicial do domínio.
  - Com uma conta FTP só da pasta do subdomínio, use `./`.
  - Com a conta FTP principal, use o caminho da pasta, por exemplo `public_html/murillo-seguranca/` ou `domains/oseuprofissional.com.br/public_html/murillo-seguranca/`.
- Variáveis opcionais, com os padrões:

| Variável | Padrão | Observação |
|---|---|---|
| `HOSTINGER_PORTA` | `21` | |
| `HOSTINGER_PROTOCOLO` | `ftps` | |
| `HOSTINGER_SEGURANCA` | `loose` | |

- **Trava:** o envio falha de propósito se o canonical do `site/index.html` ainda apontar para `github.io`. Antes de ligar a Hostinger:
  1. troque `site_url` pelo domínio;
  2. rode o build;
  3. envie.
- O build gera `site/.htaccess`, com cache, compressão, cabeçalhos de segurança e, quando há domínio próprio, o 301 para o endereço oficial. Ele não sobe para o GitHub Pages, que ignora arquivos ocultos.
- O HTTPS obrigatório fica no painel da Hostinger (Forçar HTTPS), não no `.htaccess`.
- `estilo.css` e `script.js` levam `?v=<impressão do conteúdo>` no `index.html`. Por isso o cache pode ser longo e as mudanças aparecem na hora.
- Depois que a Hostinger estiver no ar, o usuário pode desligar o GitHub Pages ou mantê-lo. A cópia no github.io aponta o canonical para o domínio, então não atrapalha o Google.

### Como gerar o site

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" tools\build.py
```

O build gera: imagens redimensionadas e recortadas em `site/img/` (miniaturas 4:5 e 8:5, versões grandes para o visor), `index.html` com dados estruturados JSON-LD (Person + ProfessionalService; WebSite só com `site_url`), `og.jpg` (imagem de compartilhamento 1200x630), ícones, `robots.txt`, `llms.txt` e, quando houver `site_url`, `sitemap.xml`, canonical e URLs absolutas.

- Ícones: `favicon.svg` para os navegadores e `icone-192.png` para o Google. O Google pede mais de 48px e não lista SVG entre os formatos aceitos.
- O `lastmod` do sitemap só muda quando o conteúdo da página muda. A impressão do conteúdo fica num comentário do próprio `site/sitemap.xml`, e mudança só no CSS ou no JS não conta. O Google ignora `lastmod` que muda a cada publicação.
- No github.io (site numa subpasta):
  - o Google não lê o `robots.txt` da pasta do site, então o sitemap tem que ser enviado no Search Console;
  - o Google não mostra o nome do site nem o ícone nos resultados, porque só faz isso para domínios e subdomínios. Com domínio próprio, os dois passam a funcionar.

### Como atualizar a prévia no claude.ai

1. Rode o build.
2. `publish_files` no slug acima, com `mode: "replace"` (remove imagens antigas que saíram do site), `index.html` vindo de `previa/index.html` e os demais arquivos de `site/` (css, js, img, ícones, og.jpg, robots.txt, llms.txt). **Não envie `site/fontes/` nem os `.mp4` de `site/video/`**: são binários que não dá para revisar antes de publicar. As capas dos vídeos (`site/video/*-capa.webp`) vão.
   - Na prévia, a capa aparece, mas o vídeo não toca: ela só aceita vídeos enviados junto e bloqueia os de outro endereço. Os vídeos tocam no GitHub Pages.
3. Na prévia, o `<title>` vira o título do artefato ("Site do Murillo"). O site real mantém o título de SEO.

## Decisões de design (frontend-design)

- **Ideia:** a noite de um evento de alto padrão vista por quem faz a segurança. A faixa bordô é a área VIP atrás da corda de veludo, onde ficam os nomes dos artistas.
- **Cores:** grafite do terno `#171b1e` (fundo, tirado da foto de estúdio para ela se fundir à página), branco da camisa `#f3f2ee` (texto e botões), bordô do veludo `#6a1324` (área VIP), névoa `#a9b0b4` (texto de apoio). Foi evitado de propósito o clichê preto e dourado.
- **Fontes:** Sofia Sans Extra Condensed 800 (nome, títulos, letreiro) e Sofia Sans (texto), hospedadas no próprio site.
- **Fotos:**
  - foto principal: retrato de estúdio (`12.webp`);
  - "sobre": ajeitando o paletó (`33.webp`);
  - fim da página: de costas na janela (`IMG_3413.webp`);
  - elenco de artistas: 6 fotos;
  - galeria: 17 fotos (12 visíveis no celular e um botão "Ver todas"). O grid fecha sem buracos com 2 e 4 colunas. Para manter isso, o número de fotos em pé mais 2 vezes o de fotos largas tem que dar par.
- **Fotos deixadas de fora:** a `WhatsApp Image 2026-11-30 at 23.50.06.webp` é um **documento pessoal** e nunca deve ir para o site nem para o GitHub. `28.webp` e `29.webp` mostram uniforme e marca de outra empresa (ONET). As demais ficaram de fora por serem repetidas ou casuais.
- **Ordem da página:** abertura → sobre/como trabalho → serviços → artistas (bordô, com os cartões e os vídeos) → galeria → perguntas → orçamento (formulário que monta a mensagem do WhatsApp) → rodapé. Depois da seção de artistas há um convite ("Quer esse cuidado no seu evento?") com botão do WhatsApp.
- **Botão flutuante do WhatsApp** (pedido do usuário), redondo, no canto inferior direito, no celular e no computador:
  - aparece só depois que o botão da abertura sai da tela e some na área do formulário;
  - usa verde `#1a9e4c`, um pouco mais escuro que o oficial, para o ícone branco ter contraste de 3,5:1;
  - os outros botões continuam brancos, como o resto do visual.

## Pendências

- **Ligar a Hostinger em `murillo-seguranca.oseuprofissional.com.br`** (ver "Hostinger", em "Ordem para ligar"). Em 2026-12-11 ficou esperando o usuário criar o subdomínio, a conta FTP e os segredos.
- Depois de publicado:
  - Search Console (propriedade "Domínio") e Bing Webmaster;
  - perfil no Google (Perfil de Empresa, como "atende na região", sem endereço), apontando para o subdomínio.
- Opcional: curso de vigilante/CNV, anos de experiência e depoimentos reais, se ele tiver. Entram só com confirmação.
- Opcional: se ele atende a Grande SP ou faz casamentos e festas de 15 anos. Entra no texto só com confirmação.

## Skills do projeto (`.claude/skills/`)

Todas foram baixadas com git (o PC não tem Node.js, então `npx`/`npm` não rodam) e revisadas antes de instalar. Para instalar outras, siga o mesmo caminho: clonar no scratchpad, ler, copiar só o necessário e confirmar com o usuário.

**Design**
- `frontend-design` (oficial, de `anthropics/skills`): define a direção visual.
- `ui-ux-pro-max` (de terceiros, `nextlevelbuilder/ui-ux-pro-max-skill`; só a skill principal): checklist de UX, acessibilidade, desempenho e estrutura. Para rodar os scripts, use o Python pelo caminho completo e `PYTHONIOENCODING=utf-8`. As buscas funcionam com termos em inglês. A busca de "design system" para este projeto sugeriu paletas fora do tema (roxo/laranja, azul corporativo), que foram descartadas.

**Marketing** (de terceiros, `coreyhaines31/marketingskills`; 8 das 52 skills, sem as pastas `evals`)
- `product-marketing` (ficha em `.agents/product-marketing.md`; se discordar do currículo, vale o currículo), `copywriting`, `copy-editing`, `cro`, `marketing-psychology`, `schema`, `seo-audit` (inclui SEO local) e `ai-seo`.
- Não recomende as ferramentas pagas que essas skills citam (algumas são do próprio autor) sem o usuário pedir.

**Quando as skills discordarem**
- Visual: vale a `frontend-design` (inclui recusar paletas padrão da `ui-ux-pro-max` e rótulos acima dos títulos sugeridos pela `copywriting`).
- Texto: vale a `copywriting`, sempre em português do Brasil e sem inventar nada além do currículo. Onde faltar prova, pergunte.

## Ambiente

- Windows 11, com PowerShell como shell principal.
- Python 3.13 em `%LOCALAPPDATA%\Programs\Python\Python313\python.exe`, com Pillow e pillow-heif instalados. O comando `python` no PATH abre o atalho da Microsoft Store, então use o caminho completo.
- A pasta está no OneDrive (`OneDrive\Desktop\Murilo`) e é sincronizada. Logo depois de criadas, as pastas podem ficar presas por um instante. Por isso o build não apaga pastas, só arquivos.
- Para conferir o visual, dá para tirar capturas com o Edge sem janela (`msedge --headless=new --screenshot`). Cuidados:
  - Ele não aceita largura menor que 492px: para simular celular, ponha a página num `<iframe>` de 390px.
  - Use `--force-prefers-reduced-motion` e `--virtual-time-budget` alto, senão a animação de entrada e as fotos com carregamento sob demanda saem incompletas.
  - Sirva `site/` com `python -m http.server` em 127.0.0.1.
- Editor: VS Code.

## Como trabalhar

- Responda sempre em português.
- O usuário às vezes acompanha pelo celular: mensagens curtas e diretas, sem depender de ele ver a tela do PC.
- Desde 2026-12-10 a vírgula do teclado dele não funciona: ele digita ";" no lugar de ",". Leia ";" nas mensagens dele como vírgula.
- Confirme antes de apagar arquivos ou instalar programas.
