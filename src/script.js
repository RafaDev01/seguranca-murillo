{
  /* ---------- Pedido de orçamento: monta a mensagem do WhatsApp ---------- */
  const form = document.getElementById('pedido');
  const previa = document.getElementById('previa');
  const enviar = document.getElementById('enviar');

  const dataBR = (v) => {
    // "2026-12-20" -> "20/12/2026" (sem Date(), para não cair em UTC)
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || '');
    return m ? `${m[3]}/${m[2]}/${m[1]}` : '';
  };

  const montar = () => {
    const f = new FormData(form);
    const limpo = (k) => String(f.get(k) || '').trim();
    const linhas = [form.dataset.saudacao];
    const tipo = limpo('tipo');
    const data = dataBR(limpo('data'));
    const local = limpo('local');
    const pessoas = limpo('pessoas');
    const detalhes = limpo('detalhes');
    if (tipo) linhas.push(`Serviço: ${tipo}`);
    if (data) linhas.push(`Data: ${data}`);
    if (local) linhas.push(`Local: ${local}`);
    if (pessoas) linhas.push(`Convidados: ${pessoas}`);
    if (detalhes) linhas.push(`Detalhes: ${detalhes}`);
    const texto = linhas.join('\n');
    previa.textContent = texto;
    enviar.href = `https://wa.me/${form.dataset.wa}?text=${encodeURIComponent(texto)}`;
  };

  if (form && previa && enviar) {
    form.addEventListener('input', montar);
    form.addEventListener('change', montar);
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      montar();
      enviar.click();
    });
    montar();
  }

  /* ---------- Botão flutuante do WhatsApp ----------
     aparece depois do botão da abertura e some na área do formulário */
  const whats = document.getElementById('whats');
  const acoesHero = document.getElementById('acoes-hero');
  const orcamento = document.getElementById('orcamento');
  if (whats && acoesHero && orcamento && 'IntersectionObserver' in window) {
    let heroVisivel = true;
    let orcVisivel = false;
    const atualizarWhats = () => {
      const ativo = !heroVisivel && !orcVisivel;
      whats.classList.toggle('ativa', ativo);
      whats.inert = !ativo;
    };
    const obsWhats = new IntersectionObserver((entradas) => {
      for (const en of entradas) {
        if (en.target === acoesHero) heroVisivel = en.isIntersecting;
        if (en.target === orcamento) orcVisivel = en.isIntersecting;
      }
      atualizarWhats();
    });
    obsWhats.observe(acoesHero);
    obsWhats.observe(orcamento);
  }

  /* ---------- Galeria: mostrar todas no celular ---------- */
  const grade = document.getElementById('grade');
  const maisFotos = document.getElementById('mais-fotos');
  if (grade && maisFotos) {
    maisFotos.addEventListener('click', () => {
      grade.classList.add('aberta');
      maisFotos.hidden = true;
      const primeiraExtra = grade.querySelector('.extra a');
      if (primeiraExtra) primeiraExtra.focus();
    });
  }

  /* ---------- Visor de fotos e vídeos ---------- */
  const visor = document.getElementById('visor');
  const visorImg = document.getElementById('visor-img');
  const visorVideo = document.getElementById('visor-video');
  const contagem = document.getElementById('visor-contagem');
  const fechar = document.getElementById('visor-fechar');
  const ant = document.getElementById('visor-ant');
  const prox = document.getElementById('visor-prox');
  // cada grupo (galeria, elenco de artistas, vídeos) navega só entre os próprios itens
  const grupos = ['grade', 'elenco', 'lista-videos']
    .map((id) => document.getElementById(id))
    .filter(Boolean)
    .map((g) => Array.from(g.querySelectorAll('a')))
    .filter((g) => g.length);
  let links = [];
  let atual = 0;
  let quemAbriu = null;

  const ehVideo = (a) => a.dataset.tipo === 'video';

  const pararVideo = () => {
    if (!visorVideo || !visorVideo.getAttribute('src')) return;
    visorVideo.pause();
    visorVideo.removeAttribute('src');
    visorVideo.load(); // interrompe o download
  };

  const mostrar = (i) => {
    atual = (i + links.length) % links.length;
    const a = links[atual];
    const miniatura = a.querySelector('img');
    const video = ehVideo(a) && visorVideo;
    const w = Number(a.dataset.w) || 0;
    const h = Number(a.dataset.h) || 0;
    pararVideo();
    visorImg.hidden = !!video;
    if (visorVideo) visorVideo.hidden = !video;
    if (video) {
      visorImg.removeAttribute('src');
      visorVideo.poster = a.dataset.poster || '';
      if (w && h) visorVideo.style.setProperty('--r', String(w / h));
      else visorVideo.style.removeProperty('--r');
      visorVideo.setAttribute('aria-label', a.getAttribute('aria-label') || '');
      visorVideo.src = a.getAttribute('href');
      // a pessoa tocou no vídeo para assistir: começa a tocar; se o navegador barrar, fica o botão play
      const p = visorVideo.play();
      if (p) p.catch(() => {});
    } else {
      visorImg.src = a.getAttribute('href');
      visorImg.width = w;
      visorImg.height = h;
      visorImg.alt = miniatura ? miniatura.alt : '';
    }
    const nome = video ? 'Vídeo' : 'Foto';
    visor.setAttribute('aria-label', video ? 'Vídeo' : 'Foto ampliada');
    fechar.setAttribute('aria-label', `Fechar ${nome.toLowerCase()}`);
    ant.setAttribute('aria-label', video ? 'Vídeo anterior' : 'Foto anterior');
    prox.setAttribute('aria-label', video ? 'Próximo vídeo' : 'Próxima foto');
    contagem.textContent = `${nome} ${atual + 1} de ${links.length}`;
    // pré-carrega as vizinhas (dos vídeos, só a capa)
    for (const d of [1, -1]) {
      const viz = links[(atual + d + links.length) % links.length];
      const pre = new Image();
      pre.src = ehVideo(viz) ? viz.dataset.poster : viz.getAttribute('href');
    }
  };

  if (visor && visorImg && typeof visor.showModal === 'function' && grupos.length) {
    grupos.forEach((grupo) => {
      grupo.forEach((a, i) => {
        a.addEventListener('click', (e) => {
          if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
          e.preventDefault();
          links = grupo;
          quemAbriu = a;
          mostrar(i);
          visor.showModal();
          fechar.focus(); // e não o vídeo: assim as setas do teclado trocam de item
        });
      });
    });
    fechar.addEventListener('click', () => visor.close());
    ant.addEventListener('click', () => mostrar(atual - 1));
    prox.addEventListener('click', () => mostrar(atual + 1));
    visor.addEventListener('keydown', (e) => {
      if (e.target === visorVideo) return; // no vídeo, as setas avançam e voltam o próprio vídeo
      if (e.key === 'ArrowLeft') { e.preventDefault(); mostrar(atual - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); mostrar(atual + 1); }
    });
    // arrastar para o lado troca de foto (em cima do vídeo não, para não brigar com a barra dele)
    let x0 = null;
    let arrastou = false;
    visor.addEventListener('pointerdown', (e) => {
      arrastou = false;
      x0 = e.pointerType !== 'mouse' && e.target !== visorVideo ? e.clientX : null;
    });
    visor.addEventListener('pointerup', (e) => {
      if (x0 === null) return;
      const dx = e.clientX - x0;
      x0 = null;
      if (Math.abs(dx) > 50) { arrastou = true; mostrar(atual + (dx < 0 ? 1 : -1)); }
    });
    // toque fora da foto fecha (mas não logo depois de arrastar)
    visor.addEventListener('click', (e) => {
      if (arrastou) { arrastou = false; return; }
      if (e.target === visor || e.target.classList.contains('visor-quadro')) visor.close();
    });
    visor.addEventListener('close', () => {
      pararVideo();
      visorImg.removeAttribute('src');
      if (quemAbriu) quemAbriu.focus();
    });
  }
}
