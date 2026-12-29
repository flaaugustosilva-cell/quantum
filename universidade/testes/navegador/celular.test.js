'use strict';
// Rodada 006: atalhos do ícone, cartão da tela inicial e conta que muda durante a sincronização. Dados fictícios.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const { servidor, RAIZ } = require('./apoio');

const U = 'up_universidade_v1';
async function abrir(nav, srv, hash = '', preparar = null) {
  const ctx = await nav.newContext({ viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true });
  const p = await ctx.newPage(), erros = [];
  p.on('pageerror', e => erros.push(e.message));
  await p.route('**/*', r => r.request().url().startsWith(srv.url) ? r.continue() : r.abort());
  if (preparar) await p.addInitScript(preparar);
  await p.goto(srv.url + hash);
  await p.waitForFunction(() => window.__universidade && window.UPConta && window.UPQ);
  return { p, ctx, erros };
}
const guardado = p => p.evaluate(k => localStorage.getItem(k), U);

test('atalhos do ícone: Continuar e Revisar com um toque; endereço desconhecido abre a tela inicial', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const m = JSON.parse(fs.readFileSync(path.join(RAIZ, 'manifest.webmanifest'), 'utf8'));
    // O Android mostra os primeiros: os dois de estudo vêm antes.
    assert.deepEqual(m.shortcuts.map(a => a.url), ['./#continuar', './#revisar', './#quantum', './#estudar']);

    let a = await abrir(nav, srv, '#continuar');
    await a.p.locator('.pc-passo, [data-es="pc-concluir"], [data-es="pc-voltar"]').first().waitFor();
    let s = await a.p.evaluate(() => ({ aba: __universidade.S.tab, un: __universidade.S.pcUn, passo: __universidade.S.pcPasso, piloto: __universidade.S.percursoPiloto, hash: location.hash }));
    assert.deepEqual([s.aba, s.un, s.hash], ['percurso', 'M01.U01', '#estudar']);
    assert.ok(s.passo);
    assert.ok(!s.piloto || Object.values(s.piloto).every(r => !Object.keys(r.passos || {}).length), 'abrir não marca etapa como feita');
    assert.deepEqual(a.erros, []);
    // Com o App já aberto (a janela recebe o endereço novo), o atalho também vale.
    await a.p.evaluate(() => { location.hash = '#revisar'; });
    await a.p.waitForFunction(() => __universidade.S.exSub === 'revisar' && __universidade.S.tab === 'exercicios');
    await a.ctx.close();

    a = await abrir(nav, srv, '#revisar');
    s = await a.p.evaluate(() => [__universidade.S.tab, __universidade.S.exSub, document.body.classList.contains('up-casa')]);
    assert.deepEqual(s, ['exercicios', 'revisar', false]);
    await a.ctx.close();

    for (const h of ['', '#outra', '#continuar-x']) {
      a = await abrir(nav, srv, h);
      assert.equal(await a.p.evaluate(() => document.body.classList.contains('up-casa')), true, h);
      assert.deepEqual(a.erros, []);
      await a.ctx.close();
    }
  } finally { await nav.close(); await srv.fechar(); }
});

test('cartão da tela inicial mostra a etapa e o tempo; unidade sem aula não quebra a Trilha', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const a = await abrir(nav, srv, '', () => {
      if (localStorage.getItem('ini')) return;
      localStorage.setItem('ini', '1');
      localStorage.setItem('up_universidade_v1', JSON.stringify({ percursoPiloto: { 'M01.U01@v2': { passos: { 'u01-aula': { feito: '2000-01-02' } }, respostas: {}, escolhas: {}, ajudas: [], devolutivas: [], transferencia: [] } } }));
    });
    const c = a.p.locator('#up-q #continuar, #continuar').first();
    await c.waitFor();
    assert.match(await c.textContent(), /Continuar: etapa 1 de 7 · \d+ min/);
    assert.deepEqual(await c.locator('u').evaluateAll(x => x.map(e => e.className)), ['atual', 'feita', '', '', '', '', '']);
    for (const width of [320, 360, 390, 600, 1280]) for (const fonte of [100, 150, 200]) {
      await a.p.setViewportSize({ width, height: 740 });
      await a.p.evaluate(n => { document.documentElement.style.fontSize = n + '%'; }, fonte);
      assert.ok(await c.evaluate(e => e.scrollWidth <= e.clientWidth && e.getBoundingClientRect().height >= 44), `${width}/${fonte}`);
    }
    await a.p.evaluate(() => { document.documentElement.style.fontSize = ''; });
    await a.p.setViewportSize({ width: 360, height: 740 });
    await c.click();
    await a.p.waitForFunction(() => __universidade.S.tab === 'percurso' && __universidade.S.pcPasso);

    // A4: sem nenhuma aula cadastrada para a unidade, a faixa segue sem o botão.
    await a.p.evaluate(() => { __universidade.D.aulas.splice(0); __universidade.irPara('trilha'); });
    await a.p.locator('.up-retomar').waitFor();
    assert.equal(await a.p.locator('.up-retomar .up-aula').count(), 0);
    assert.match(await a.p.locator('.up-retomar').textContent(), /Etapa 1 de 7/);
    assert.deepEqual(a.erros, []);
  } finally { await nav.close(); await srv.fechar(); }
});

// A ponte simulada para no ponto escolhido, para a conta mudar com o pedido no ar.
const PONTE = () => {
  window.__op = []; window.__soltar = null;
  // O App define a ponte como somente leitura; aqui a simulada fica no lugar dela.
  const definir = Object.defineProperty; let simulada = null;
  Object.defineProperty = (alvo, nome, d) => definir(alvo, nome, alvo === window && nome === 'UPPonte' ? { get: () => simulada || d.value } : d);
  window.__ponte = (segurar, responder) => {
    window.__op.length = 0;
    window.__parado = new Promise((chegou, falhou) => {
      setTimeout(() => falhou(new Error('a ponte simulada não foi chamada')), 8000);
      simulada = { configurada: () => true, cofre: async (metodo, corpo) => {
        window.__op.push(metodo);
        if (metodo === segurar) { segurar = ''; await new Promise(ok => { window.__soltar = ok; chegou(); }); }
        return responder(metodo, corpo);
      } };
    });
  };
};

test('sair ou trocar de conta durante a sincronização não envia depois da saída nem mistura contas', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const a = await abrir(nav, srv, '#estudar', PONTE), antes = await guardado(a.p);
    const r = await a.p.evaluate(async () => {
      const C = UPConta, saida = {}, vazio = m => m === 'GET' ? { status: 200, dados: { cofre: null } } : { status: 200, dados: { cofre_versao: 'v-antiga' } };
      const meta = () => { const m = C.lerMeta(); return [m.ativa, m.versao, m.enviado, m.sincronizadoEm]; };
      // C1 e C2
      for (const onde of ['GET', 'POST']) {
        __ponte(onde, vazio);
        await C.ativar(C.novoCodigo());
        const s = C.sincronizar(); await __parado;
        await C.sair(); __soltar();
        saida[onde] = [(await s).estado, [...__op], meta(), C.situacao()];
      }
      // C3: a cópia central ficou com o código antigo; a conta nova precisa descobrir isso sozinha.
      const antigo = C.novoCodigo(); let central = null;
      __ponte('POST', (m, corpo) => { if (m === 'POST') central = { versao: 'v-antiga', dados: corpo.dados }; return { status: 200, dados: m === 'GET' ? { cofre: central } : { cofre_versao: 'v-antiga' } }; });
      await C.ativar(antigo);
      const s1 = C.sincronizar(); await __parado;
      await C.sair(); await C.ativar(C.novoCodigo());
      const s2 = C.sincronizar(); __soltar();
      saida.troca = [(await s1).estado, (await s2).estado, [...__op], meta(), C.situacao().nivel];
      await C.sair();
      // C4: outra aba sai da conta (só o registro muda).
      __ponte('GET', vazio);
      await C.ativar(C.novoCodigo());
      const s3 = C.sincronizar(); await __parado;
      localStorage.setItem(C.META, JSON.stringify(Object.assign(C.lerMeta(), { ativa: false }))); __soltar();
      saida.outraAba = [(await s3).estado, [...__op]];
      return saida;
    });
    const fora = [false, null, '', ''];
    assert.deepEqual(r.GET, ['parada', ['GET'], fora, null]);
    assert.deepEqual(r.POST, ['parada', ['GET', 'POST'], fora, null]);
    assert.deepEqual(r.troca, ['parada', 'codigo', ['GET', 'POST', 'GET'], [true, null, '', ''], 'atencao']);
    assert.deepEqual(r.outraAba, ['parada', ['GET']]);
    assert.equal(await guardado(a.p), antes, 'os estudos não mudam');
    assert.deepEqual(a.erros, []);
  } finally { await nav.close(); await srv.fechar(); }
});

test('aba ultrapassada durante "Sincronizar agora" troca o aviso em vez de ficar em "Sincronizando..."', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const a = await abrir(nav, srv, '#estudar', PONTE);
    await a.p.evaluate(async () => {
      __ponte('GET', () => ({ status: 200, dados: { cofre: null } }));
      await UPConta.ativar(UPConta.novoCodigo());
      __universidade.abrirConta();
      document.querySelector('#up-conta [data-conta="sincronizar"]').click();
      await __parado;
    });
    assert.match(await a.p.textContent('#up-conta'), /Sincronizando\.\.\./);
    await a.p.evaluate(() => {
      localStorage.setItem('up_universidade_v1', JSON.stringify({ alterado: true }));
      window.dispatchEvent(new StorageEvent('storage', { key: 'up_universidade_v1' }));
      __soltar();
    });
    await a.p.locator('#up-conta', { hasText: 'Esta janela está desatualizada' }).waitFor();
    assert.deepEqual(await a.p.evaluate(() => __op), ['GET']);
  } finally { await nav.close(); await srv.fechar(); }
});

test('duas abas: a conta que muda em uma vale na outra, na tela e no que estava esperando', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const a = await abrir(nav, srv, '#estudar', PONTE);
    // Outra aba do mesmo App, só com o registro da conta: não assume a vez de gravar os estudos.
    const outra = await a.ctx.newPage(); await outra.goto(srv.url + '/manifest.webmanifest');
    const mudarFora = m => outra.evaluate(x => localStorage.setItem('up_conta_v1', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('up_conta_v1')), x))), m);
    const lidos = async () => JSON.parse(await guardado(a.p)).un, estudos = await lidos();
    const r = await a.p.evaluate(async () => {
      const C = UPConta;
      __ponte('GET', () => ({ status: 200, dados: { cofre: null } }));
      await C.ativar(C.novoCodigo());
      __universidade.abrirConta();
      document.querySelector('#up-conta [data-conta="sincronizar"]').click();
      await __parado;
      return document.querySelector('#up-conta').textContent;
    });
    assert.match(r, /Sincronizando\.\.\./);
    await mudarFora({ ativa: false });
    await a.p.locator('#up-conta', { hasText: 'A conta mudou em outra janela' }).waitFor();
    await a.p.evaluate(() => __soltar());
    await a.p.waitForTimeout(200);
    assert.doesNotMatch(await a.p.textContent('#up-conta'), /Sincronizando/);
    assert.deepEqual(await a.p.evaluate(() => __op), ['GET']);
    assert.deepEqual(await lidos(), estudos);

    // Estudos da conta A já esperavam "Atualizar" quando a outra aba entrou na conta B: não entram, e B não herda a versão de A.
    const origem = await abrir(nav, srv, '#estudar', PONTE);
    await origem.p.evaluate(k => {
      const x = JSON.parse(localStorage.getItem(k)); x.un = { 'M01.U02': { passo: 3, revisoes: [], erros: [], fonte: 'FICTICIO' } };
      UPNucleo.congelar(); localStorage.setItem(k, JSON.stringify(x));
    }, U);
    await origem.p.reload(); await origem.p.waitForFunction(() => window.__universidade && window.UPConta);
    const [codigo, dados] = await origem.p.evaluate(async () => {
      let enviado = null; const C = UPConta, codigo = C.novoCodigo();
      __ponte('', (m, corpo) => { if (m === 'POST') enviado = corpo.dados; return { status: 200, dados: m === 'GET' ? { cofre: null } : { cofre_versao: 'va' } }; });
      await C.ativar(codigo); await C.sincronizar();
      return [codigo, enviado];
    });
    await origem.ctx.close();
    const receber = () => a.p.evaluate(async ([codigo, dados]) => {
      __ponte('', () => ({ status: 200, dados: { cofre: { versao: 'va', dados } } }));
      await UPConta.ativar(codigo);
      return [(await UPConta.sincronizar()).estado, UPConta.temRecebida()];
    }, [codigo, dados]);
    assert.deepEqual(await receber(), ['recebida', true]);
    await mudarFora({ impressao: 'conta-b', versao: null, pendente: null });
    const fim = await a.p.evaluate(() => [UPConta.aplicarRecebida(), UPConta.temRecebida(), UPConta.lerMeta().versao, UPConta.lerMeta().impressao]);
    assert.deepEqual(fim, [false, false, null, 'conta-b']);
    assert.deepEqual(await lidos(), estudos);
    // Sem troca de conta, a junção continua valendo.
    assert.deepEqual(await receber(), ['recebida', true]);
    assert.equal(await a.p.evaluate(() => UPConta.aplicarRecebida()), true);
    assert.equal((await lidos())['M01.U02'].passo, 3);
    await a.ctx.close();
  } finally { await nav.close(); await srv.fechar(); }
});

test('M01.U04 fica disponível como prévia sem mudar o progresso', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const { p } = await abrir(nav, srv, '#estudar');
    const antes = await guardado(p);
    await p.locator('.up-previa > summary').first().click();
    await p.locator('.up-previa details summary').click();
    assert.match(await p.locator('.up-previa').first().innerText(), /OpenStax/);
    assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    assert.equal(await guardado(p), antes);
  } finally { await nav.close(); await srv.fechar(); }
});

test('quatro esperas da conta vezes três interrupções', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    for (const fase of ['GET', 'cifra', 'POST', '409']) for (const acao of ['sair', 'trocar', 'aba']) {
      const { p, ctx } = await abrir(nav, srv, '#estudar', PONTE);
      const antes = await guardado(p);
      await p.evaluate(async fase => {
        const C = UPConta;
        await C.ativar(C.novoCodigo());
        __ponte(fase === '409' ? 'POST' : fase, m => m === 'GET'
          ? { status: 200, dados: { cofre: null } }
          : { status: fase === '409' ? 409 : 200, dados: { cofre_versao: 'antiga' } });
        if (fase === 'cifra') {
          const cifrar = crypto.subtle.encrypt.bind(crypto.subtle);
          window.__parado.catch(() => {});
          window.__parado = new Promise(ok => {
            crypto.subtle.encrypt = async (...args) => {
              const dados = await cifrar(...args);
              await new Promise(fim => { window.__soltar = fim; ok(); });
              return dados;
            };
          });
        }
        window.__pendente = C.sincronizar();
        await __parado;
      }, fase);
      if (acao === 'aba') {
        const outra = await ctx.newPage();
        await outra.route('**/*', r => r.request().url().startsWith(srv.url) ? r.continue() : r.abort());
        await outra.goto(srv.url + '#estudar');
        await outra.waitForFunction(() => window.UPConta);
        await outra.evaluate(() => UPConta.sair());
      } else await p.evaluate(async acao => {
        await UPConta.sair();
        if (acao === 'trocar') await UPConta.ativar(UPConta.novoCodigo());
      }, acao);
      const fim = await p.evaluate(async () => {
        const meta = localStorage.getItem(UPConta.META);
        __soltar();
        return [(await __pendente).estado, [...__op], meta === localStorage.getItem(UPConta.META)];
      });
      assert.deepEqual(fim, ['parada', ['GET','cifra'].includes(fase) ? ['GET'] : ['GET','POST'], true], fase + acao);
      assert.equal(await guardado(p), antes);
      await ctx.close();
    }
  } finally { await nav.close(); await srv.fechar(); }
});

test('a resposta da fonte corrigida é superada, refeita e não grava nada', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const { p } = await abrir(nav, srv, '#estudar');
    const antes = await guardado(p), cartao = p.locator('.up-fonte'), retorno = cartao.locator('.up-fonte-retorno');
    const responder = async valor => {
      await p.fill('#up-fonte-palpite', valor);
      await cartao.getByRole('button', { name: 'Conferir' }).click();
      return retorno.innerText();
    };
    await cartao.locator('summary').click();
    assert.match(await responder('6.000'), /só o número/);
    assert.match(await responder('5'), /Ainda não/);
    assert.match(await responder('6'), /120\/20 = 6 m\/s \(F1, versão 1\)/);
    await cartao.getByRole('button', { name: 'Chegou uma correção da fonte' }).click();
    assert.match(await cartao.innerText(), /Superada[\s\S]*120\/20 = 6 m\/s/);
    assert.equal(await p.evaluate(() => document.activeElement.id), 'up-fonte-palpite');
    assert.match(await responder('6'), /Ainda não/);
    assert.match(await responder(' 5 m/s '), /100\/20 = 5 m\/s \(F1, versão 2\)/);
    for (const width of [320, 360, 390, 768]) {
      await p.setViewportSize({ width, height: 800 });
      assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `rolagem em ${width}`);
    }
    assert.equal(await guardado(p), antes);
  } finally { await nav.close(); await srv.fechar(); }
});

test('M01.U03: evidência da aula, duração e correção sem gravar progresso', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const { p, erros } = await abrir(nav, srv, '#estudar');
    await p.evaluate(() => {
      const bloco = window.UP_UNIDADES_LISTA.find(u => u.codigo === 'M01.U03').etapas.find(e => e.id === 'b1');
      assertPontoRegistrado(bloco);
      bloco.pontos.reverse();
      function assertPontoRegistrado(b) {
        if (!b.pontos.includes(b.afirmacoes.confirmacaoProvisoria)) {
          throw new Error('A afirmação usada na prática precisa constar também no texto da aula.');
        }
      }
    });
    await p.locator('[data-es="abrir-un"][data-v="M01.U03"]').first().evaluate(b => b.click());
    const aula = p.locator('.up-evidencia'), antes = await guardado(p);
    assert.match(await aula.innerText(), /Confirmação favorece/);
    await aula.locator('[data-es="fonte-trocar"]').click();
    await aula.locator('summary').click();
    assert.match(await aula.innerText(), /20 s nas duas versões/);
    await p.fill('#up-fonte-palpite', '5');
    await p.press('#up-fonte-palpite', 'Enter');
    assert.match(await aula.innerText(), /100\/20 = 5 m\/s/);
    for (const width of [320, 360, 390, 768, 1280]) {
      await p.setViewportSize({ width, height: 800 });
      assert.ok(await aula.evaluate(a => a.scrollWidth <= a.clientWidth + 1));
    }
    assert.deepEqual(erros, []);
    assert.equal(await guardado(p), antes);
  } finally { await nav.close(); await srv.fechar(); }
});


test('primeira sessão de 2027 tem prática acessível e funciona offline sem gravar domínio', async () => {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const { p, erros } = await abrir(nav, srv, '#estudar');
    await p.clock.setFixedTime(new Date(2027, 0, 4, 12));
    await p.evaluate(() => window.__universidade.irPara('trilha'));
    const sessao = p.getByRole('region', { name: 'Raciocínio crítico na prática' });
    const antes = await guardado(p);
    await p.context().setOffline(true);
    assert.equal(await sessao.locator('time').getAttribute('datetime'), '2027-01-04');
    const resumo = sessao.getByText('Primeira sessão', { exact: true });
    await resumo.focus();
    await p.keyboard.press('Enter');
    const avancado = sessao.getByText('Avançado · Como estimar um efeito causal?');
    await avancado.focus();
    await p.keyboard.press('Enter');
    assert.match(await sessao.innerText(), /intervalo de incerteza/);
    await sessao.getByText('Português, inglês, mandarim e Libras', { exact: true }).click();
    assert.equal(await sessao.locator('[lang="zh-Hans"]').count(), 2);
    for (const width of [320, 390, 1280]) {
      await p.setViewportSize({ width, height: 800 });
      assert.ok(await sessao.evaluate(el => el.scrollWidth <= el.clientWidth + 1));
    }
    assert.equal(await guardado(p), antes);
    await sessao.getByRole('button', { name: /Abrir M01.U03/ }).click();
    assert.match(await p.locator('.up-evidencia').innerText(), /Confirmação favorece/);
    await p.clock.setFixedTime(new Date(2027, 0, 5, 12));
    await p.evaluate(() => window.__universidade.irPara('trilha'));
    assert.equal(await sessao.count(), 0);
    assert.equal(await p.getByRole('button', { name: 'Recuperar progresso de uma cópia' }).isVisible(), true);
    assert.deepEqual(erros, []);
  } finally { await nav.close(); await srv.fechar(); }
});
