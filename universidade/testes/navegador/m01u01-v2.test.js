'use strict';
// Piloto v2 de M01.U01 (21/12/2026): conteúdo do caderno auditado, aula em blocos, rascunho automático, pistas graduais,
// pedido de tutoria ao Q, resumo de evidências por objetivo, tarefas das revisões e três perfis de estudante.
// Só dados fictícios, num navegador isolado (Chromium do Playwright). Nenhum pedido sai para a internet.
// Perfis: A atinge o domínio esperado; B tem dificuldades; C interrompe e retoma. O domínio NUNCA é dado pelo app:
// só o registro explícito da avaliação (feita fora, pelo professor) muda o nível, e só com evidência.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const { servidor, FICTICIOS, MARCAS, RAIZ } = require('./apoio');

const CAPT = process.env.CAPTURAS || '';
async function abrir(nav, srv, { largura = 390, ini = FICTICIOS, hora = null, semQ = false } = {}) {
  const ctx = await nav.newContext({ viewport: { width: largura, height: 844 } });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: srv.url });
  const p = await ctx.newPage();
  p.setDefaultTimeout(7000);
  if (hora) await p.clock.install({ time: new Date(hora) });
  const erros = [], externos = [];
  p.on('pageerror', e => erros.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) erros.push(m.text()); });
  await p.addInitScript(dados => {
    if (sessionStorage.getItem('iniciado')) return;
    sessionStorage.setItem('iniciado', '1');
    for (const [k, v] of Object.entries(dados)) localStorage.setItem(k, JSON.stringify(v));
  }, ini);
  await p.route('**/*', r => {
    const url = r.request().url();
    if (!url.startsWith(srv.url)) { externos.push(url); return r.abort(); }
    if (semQ && url.includes('app/consulta.js')) return r.abort();
    return r.continue();
  });
  await p.goto(srv.url + '#estudar');
  await p.evaluate(() => window.__universidade.irPara('percurso'));
  return { p, erros, externos };
}
const estado = p => p.evaluate(() => JSON.parse(localStorage.getItem('up_universidade_v1')));
const reg = async p => ((await estado(p)).percursoPiloto || {})['M01.U01@v2'] || {};
async function guardar(p, passo, campo, texto) {
  await p.fill(`#pc-c-${passo}-${campo}`, texto);
  await p.click(`[data-es="pc-guardar"][data-v="${passo}:${campo}"]`);
}
const abrirPasso = async (p, id) => { if (await p.locator('[data-es="pc-voltar"]').count()) await p.locator('[data-es="pc-voltar"]').first().click(); await p.click(`.tl-nos [data-es="pc-abrir"][data-p="${id}"], .pc-camada [data-es="pc-abrir"][data-p="${id}"], details [data-es="pc-abrir"][data-p="${id}"]`); };
const feito = p => p.click('[data-es="pc-feito"]');
const voltar = async p => { if (await p.locator('[data-es="pc-voltar"]').count()) await p.locator('[data-es="pc-voltar"]').first().click(); };
const foto = async (p, nome) => { if (CAPT) await p.screenshot({ path: path.join(CAPT, nome + '.png'), fullPage: nome.startsWith('09') }); };
async function preservados(p) {
  for (const [k, ok] of Object.entries(MARCAS)) assert.ok(await p.evaluate(([k2, f]) => (new Function('o', 'return (' + f + ')(o)'))(JSON.parse(localStorage.getItem(k2))), [k, ok.toString()]), 'registro preservado: ' + k);
}

// Percorre a aula bloco a bloco (cada bloco só abre depois da resposta do anterior).
async function fazerAula(p, prefixo) {
  const blocos = ['a-recupere', 'b-tente', 'c-pergunta', 'd-explique', 'e-previsao', 'f-confira', 'g-limite'];
  for (let i = 0; i < blocos.length; i++) {
    await guardar(p, 'u01-aula', blocos[i], `${prefixo}-${blocos[i]}`);
    if (i < 7) { assert.equal(await p.locator('[data-es="pc-bloco"]').count(), 1, 'botão do próximo bloco depois de responder'); await p.click('[data-es="pc-bloco"]'); }
  }
  assert.match(await p.textContent('.pc-blocos'), /Bloco 8 de 8/);
  await guardar(p, 'u01-aula', 'explique', prefixo + '-EXPLIQUE');
  await feito(p);
}

test('Perfil A (domínio esperado): percurso completo, resumo com evidências por objetivo e devolutiva; domínio só por registro explícito', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const { p, erros, externos } = await abrir(nav, srv);
    assert.match(await p.textContent('.pc-banner'), /PILOTO/);
    await foto(p, '01-trilha-390');
    await p.click('[data-es="pc-continuar"]');
    for (const c of ['vejo', 'explicacao', 'teste', 'nao-sei']) await guardar(p, 'u01-diagnostico', c, 'A-DIAG-' + c);
    await feito(p);
    // Aula: blocos progressivos; o segundo bloco não aparece antes da resposta do primeiro
    assert.match(await p.locator('.pc-passo > small').textContent(), /u01-aula/);
    assert.equal(await p.locator('.pc-bloco-aula').count(), 1);
    assert.equal(await p.locator('[data-es="pc-bloco"]').count(), 0);
    await foto(p, '02-aula-bloco-390');
    await fazerAula(p, 'A');
    // Exercício com justificativas e todas certas → sem recuperação recomendada
    await guardar(p, 'u01-relato-causa', 'justificativas', 'A-JUST');
    const certo = { g1: 'registro', g2: 'interpretacao', g3: 'registro', g4: 'interpretacao', g5: 'registro', g6: 'interpretacao' };
    for (const [k, v] of Object.entries(certo)) await p.click(`[data-es="pc-escolher"][data-v="u01-relato-causa:${k}"][data-o="${v}"]`);
    assert.equal(await p.locator('.pc-errada').count(), 0);
    await guardar(p, 'u01-relato-causa', 'hipotese-testavel', 'A-HIPOTESE');
    await feito(p);
    // Materiais: previsão, fichas, demonstração; marca o texto como estudado
    for (const c of ['previsao', 'ficha-texto', 'texto-perguntas', 'ml-estimativa', 'ml-medidas', 'ml-explique', 'acrescentou']) await guardar(p, 'u01-fontes', c, 'A-FONTES-' + c);
    await p.click('[data-es="pc-mat"][data-id="pc-ilusoes"][data-v="Concluído"]');
    await p.click('[data-es="pc-mat"][data-id="pc-muller-lyer"][data-v="Concluído"]');
    await foto(p, '03-materiais-390');
    await feito(p);
    for (const c of ['hipoteses', 'condicoes', 'a-seco', 'a-agua', 'b-agua', 'retorno-a', 'fora-copo', 'interprete', 'limites', 'conclusao']) await guardar(p, 'u01-laboratorio', c, 'A-LAB-' + c);
    assert.equal(await p.locator('summary', { hasText: 'Conferir com uma resposta-modelo' }).count(), 1);
    await foto(p, '04-laboratorio-390');
    await feito(p);
    for (const c of ['sintese', 'atencao-experiencia', 'instrumento', 'mudaria', 'mudanca', 'duvida']) await guardar(p, 'u01-sintese', c, 'A-SINT-' + c);
    await feito(p);
    // Avaliação: sem pistas nem tutoria; resumo completo; tudo feito e o domínio continua NA
    assert.match(await p.locator('.pc-passo > small').textContent(), /u01-avaliacao/);
    assert.equal(await p.locator('[data-es="pc-pista"], [data-es="pc-pedido-q"]').count(), 0, 'avaliação independente sem pistas');
    assert.match(await p.textContent('#main-content'), /Avaliação independente: aqui não há pistas/);
    const resumo = await p.inputValue('.pc-resumo');
    for (const x of ['Versão do percurso: PILOTO v2', 'O1 Distinguir', 'Original (', 'A-DIAG-vejo', 'A-LAB-conclusao', 'evidências do laboratório', 'A-SINT-sintese',
      'ESTUDADO (Concluído): Ilusões', 'Não marcados como estudados', 'Evidências por objetivo', 'O3:', '6 de 6 certas', 'Dúvida: A-SINT-duvida', 'Ajudas recebidas', 'Pronto, estudei. M01.U01.'])
      assert.ok(resumo.includes(x), 'resumo sem: ' + x);
    assert.match(resumo, /- O1 .*NA \(não avaliado\)/, 'concluir etapas não dá domínio');
    assert.doesNotMatch(resumo, /\bXP\b|SEGREDO|FICTICIO-NOTA/);
    await foto(p, '05-avaliacao-390');
    // Devolutiva (vinda do professor) e registro explícito D3 com evidência de tarefa inédita
    await p.fill('#pc-dv-t', 'A-DEVOLUTIVA: O1 D3, O2 D3, O3 D3');
    await p.click('[data-es="pc-devolutiva"]');
    await voltar(p);
    await p.evaluate(() => document.querySelectorAll('.pc-acomp details').forEach(d => { d.open = true; }));
    for (const o of ['o1', 'o2', 'o3']) {
      await p.selectOption(`#pc-av-n-${o}`, 'D3'); await p.selectOption(`#pc-av-m-${o}`, 'Domínio');
      await p.fill(`#pc-av-e-${o}`, 'A-EVIDENCIA caso inédito na conversa'); await p.check(`#pc-av-i-${o}`);
      await p.click(`[data-es="pc-avaliar"][data-v="${o}"]`);
      await p.evaluate(() => document.querySelectorAll('.pc-acomp details').forEach(d => { d.open = true; }));
    }
    const r = await reg(p);
    assert.deepEqual(['o1', 'o2', 'o3'].map(o => r.aval[o][0].nivel), ['D3', 'D3', 'D3']);
    assert.equal(Object.keys(r.passos).filter(k => !k.startsWith('u01-ap') && !k.startsWith('u01-rec')).length, 7);
    const s = await estado(p);
    assert.equal(s.trilhaAtiva, 'M01.U01', 'o piloto não avança a unidade ativa');
    assert.equal((s.percurso || {})['M01.U01'], undefined, 'nada vai para o registro oficial');
    assert.deepEqual(s.un['M01.U01'].aval, {}, 'domínio do piloto não vai para o registro antigo');
    await preservados(p);
    assert.deepEqual(erros, []); assert.deepEqual(externos, []);
  } finally { await nav?.close(); await srv.fechar(); }
});

test('Perfil B (dificuldades): erros levam à recuperação; pistas viram ajudas registradas; nova tentativa sem apagar a primeira', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const { p, erros, externos } = await abrir(nav, srv);
    await p.click('[data-es="pc-continuar"]');
    // Pistas graduais: uma por vez, cada uma vira ajuda "Pista do app"
    await p.click('[data-es="pc-pista"][data-v="u01-diagnostico"]');
    await p.click('[data-es="pc-pista"][data-v="u01-diagnostico"]');
    let r = await reg(p);
    assert.equal(r.ajudas.length, 2); assert.equal(r.ajudas[0].origem, 'Pista do app'); assert.match(r.ajudas[1].texto, /^Pista 2 de 3/);
    assert.match(await p.textContent('.pc-pistas'), /Mostrar pista 3 de 3/);
    await foto(p, '06-pistas-390');
    for (const c of ['vejo', 'explicacao', 'teste', 'nao-sei']) await guardar(p, 'u01-diagnostico', c, 'B-DIAG-' + c);
    await feito(p);
    await voltar(p);
    await p.click('.tl-nos [data-es="pc-abrir"][data-p="u01-relato-causa"]');
    await guardar(p, 'u01-relato-causa', 'justificativas', 'B-JUST');
    // Confunde aparência e causa em três frases
    const resp = { g1: 'interpretacao', g2: 'interpretacao', g3: 'interpretacao', g4: 'interpretacao', g5: 'interpretacao', g6: 'interpretacao' };
    for (const [k, v] of Object.entries(resp)) await p.click(`[data-es="pc-escolher"][data-v="u01-relato-causa:${k}"][data-o="${v}"]`);
    assert.equal(await p.locator('.pc-errada').count(), 3);
    await feito(p);
    assert.match(await p.textContent('.pc-rec'), /Recuperação A/);
    // Recuperação direcionada (A) + uma recuperação escolhida (D)
    await p.click('.pc-rec [data-es="pc-abrir"][data-p="u01-rec-relato"]');
    await guardar(p, 'u01-rec-relato', 'duas-frases', 'B-REC-A');
    await feito(p);
    await voltar(p);
    await p.locator('summary', { hasText: 'Outras recuperações' }).click();
    await p.click('[data-es="pc-abrir"][data-p="u01-rec-variaveis"]');
    await guardar(p, 'u01-rec-variaveis', 'pares', 'B-REC-D');
    await feito(p);
    r = await reg(p);
    assert.ok(r.passos['u01-rec-relato'].feito && r.passos['u01-rec-variaveis'].feito);
    assert.equal(r.escolhas['u01-relato-causa:g1'].primeira, 'interpretacao', 'a primeira tentativa continua guardada');
    // Correção posterior registrada à parte
    await voltar(p);
    await p.click('.tl-nos [data-es="pc-abrir"][data-p="u01-diagnostico"]');
    await p.locator('summary').filter({ hasText: 'Corrigir ou completar' }).first().click();
    await p.fill('#pc-c-u01-diagnostico-vejo', 'B-DIAG-vejo-CORRIGIDO');
    await p.click('[data-es="pc-corrigir"][data-v="u01-diagnostico:vejo"]');
    r = await reg(p);
    assert.equal(r.respostas['u01-diagnostico:vejo'].original.texto, 'B-DIAG-vejo');
    assert.equal(r.respostas['u01-diagnostico:vejo'].correcoes[0].texto, 'B-DIAG-vejo-CORRIGIDO');
    // Avaliação abaixo da meta com erro crítico; depois nova tentativa com tarefa inédita: o histórico guarda as duas
    await voltar(p);
    await p.evaluate(() => document.querySelectorAll('.pc-acomp details').forEach(d => { d.open = true; }));
    await p.selectOption('#pc-av-n-o1', 'D1'); await p.fill('#pc-av-e-o1', 'B-EV1 confundiu aparência e causa'); await p.check('#pc-av-c-o1');
    await p.click('[data-es="pc-avaliar"][data-v="o1"]');
    await p.evaluate(() => document.querySelectorAll('.pc-acomp details').forEach(d => { d.open = true; }));
    // D3 sem marcar "tarefa inédita sem ajuda" é recusado
    await p.selectOption('#pc-av-n-o1', 'D3'); await p.fill('#pc-av-e-o1', 'B-EV2 caso novo');
    await p.click('[data-es="pc-avaliar"][data-v="o1"]');
    assert.equal((await reg(p)).aval.o1.length, 1);
    await p.evaluate(() => document.querySelectorAll('.pc-acomp details').forEach(d => { d.open = true; }));
    await p.selectOption('#pc-av-n-o1', 'D3'); await p.fill('#pc-av-e-o1', 'B-EV2 caso novo, sem ajuda'); await p.check('#pc-av-i-o1');
    await p.click('[data-es="pc-avaliar"][data-v="o1"]');
    r = await reg(p);
    assert.deepEqual(r.aval.o1.map(a => a.nivel), ['D1', 'D3']); assert.equal(r.aval.o1[0].erroCritico, true);
    // O resumo leva as ajudas (pistas) e os erros
    await p.click('.tl-nos [data-es="pc-abrir"][data-p="u01-avaliacao"]');
    const resumo = await p.inputValue('.pc-resumo');
    for (const x of ['Pista do app', 'Errei: "1. Da esquerda', '3 de 6 certas', 'Recuperação A', 'B-DIAG-vejo-CORRIGIDO', 'último registro D3']) assert.ok(resumo.includes(x), 'resumo sem: ' + x);
    await preservados(p);
    assert.deepEqual(erros, []); assert.deepEqual(externos, []);
  } finally { await nav?.close(); await srv.fechar(); }
});

test('Perfil C (interrompe e retoma): rascunho salvo sozinho, bloco e etapa onde parou voltam depois de fechar', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const { p, erros, externos } = await abrir(nav, srv);
    await p.click('[data-es="pc-continuar"]');
    for (const c of ['vejo', 'explicacao', 'teste', 'nao-sei']) await guardar(p, 'u01-diagnostico', c, 'C-DIAG-' + c);
    await feito(p);
    await guardar(p, 'u01-aula', 'a-recupere', 'C-A');
    await p.click('[data-es="pc-bloco"]');
    // Escreve sem tocar em Guardar e "fecha o app"
    await p.locator('#pc-c-u01-aula-b-tente').pressSequentially('C-RASCUNHO-SEM-GUARDAR', { delay: 5 });
    await p.waitForFunction(() => /Rascunho salvo/.test(document.querySelector('.pc-rasc')?.textContent || ''));
    let r = await reg(p);
    assert.equal(r.rascunhos['u01-aula:b-tente'].texto, 'C-RASCUNHO-SEM-GUARDAR');
    assert.equal(r.respostas['u01-aula:b-tente'], undefined, 'rascunho não é resposta original');
    await p.reload();
    // Volta à mesma etapa, no mesmo bloco, com o rascunho no campo
    assert.match(await p.locator('.pc-passo > small').textContent(), /u01-aula/);
    assert.match(await p.textContent('.pc-blocos'), /Bloco 2 de 8/);
    assert.equal(await p.inputValue('#pc-c-u01-aula-b-tente'), 'C-RASCUNHO-SEM-GUARDAR');
    await foto(p, '07-retomada-rascunho-390');
    // Ao guardar, o rascunho vira a original e sai da lista de rascunhos
    await p.click('[data-es="pc-guardar"][data-v="u01-aula:b-tente"]');
    r = await reg(p);
    assert.equal(r.respostas['u01-aula:b-tente'].original.texto, 'C-RASCUNHO-SEM-GUARDAR');
    assert.equal(r.rascunhos['u01-aula:b-tente'], undefined);
    // "Continuar" na trilha leva ao mesmo ponto
    await voltar(p);
    assert.match(await p.textContent('.pc-topo'), /Etapa 2 de 7 · 1 concluída/);
    await p.click('[data-es="pc-continuar"]');
    assert.match(await p.textContent('.pc-blocos'), /Bloco 2 de 8/);
    await preservados(p);
    assert.deepEqual(erros, []); assert.deepEqual(externos, []);
  } finally { await nav?.close(); await srv.fechar(); }
});

test('Revisões 1, 7, 30 e 90 dias com relógio simulado: tarefa de cada revisão, data real, falha volta no dia seguinte; piloto fora da agenda', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const ini = JSON.parse(JSON.stringify(FICTICIOS));
    ini.up_universidade_v1.percursoPiloto = { 'M01.U01@v2': { passos: {}, respostas: {}, escolhas: {}, ajudas: [], devolutivas: [], transferencia: [], aval: {}, conclusao: { data: '2030-01-01' }, revisoes: [], passoRev: 0, proxima: '2030-01-02' } };
    const { p, erros } = await abrir(nav, srv, { ini, hora: '2030-01-02T12:00:00' });
    const abrirAc = () => p.evaluate(() => document.querySelectorAll('.pc-acomp details').forEach(d => { d.open = true; }));
    // Primeira visita, sem etapa aberta: as ações do Acompanhamento valem para a unidade mostrada (correção de 21/12)
    assert.equal(await p.evaluate(() => JSON.parse(localStorage.getItem('up_universidade_v1')).pcPasso || ''), '');
    assert.equal(await p.locator('[data-es="pc-revisao"][data-u="M01.U01"]').count(), 2, 'botões dizem a unidade');
    await abrirAc();
    let ac = await p.textContent('.pc-acomp');
    assert.match(ac, /Próxima revisão: 02\/01\/2030 \(é hoje ou já passou\)/);
    assert.match(ac, /Desenhe de memória o percurso da luz/, 'tarefa da revisão de 1 dia');
    await foto(p, '08-revisao-390');
    // Data futura é recusada
    await p.fill('#pc-rv-d', '2030-01-05'); await p.click('[data-es="pc-revisao"][data-v="retida"]');
    assert.equal((await reg(p)).revisoes.length, 0);
    await abrirAc();
    await p.fill('#pc-rv-d', '2030-01-02'); await p.click('[data-es="pc-revisao"][data-v="retida"]');
    let r = await reg(p);
    assert.equal(r.proxima, '2030-01-09'); assert.equal(r.passoRev, 1);
    await p.clock.setFixedTime(new Date('2030-01-09T12:00:00')); await p.reload(); await p.evaluate(() => window.__universidade.irPara('percurso'));
    await abrirAc();
    assert.match(await p.textContent('.pc-acomp'), /procura um livro pela cor/, 'tarefa da revisão de 7 dias');
    await p.fill('#pc-rv-d', '2030-01-09'); await p.click('[data-es="pc-revisao"][data-v="falha"]');
    r = await reg(p);
    assert.equal(r.proxima, '2030-01-10', 'falha: testar de novo no dia seguinte'); assert.equal(r.passoRev, 1);
    await p.clock.setFixedTime(new Date('2030-01-10T12:00:00')); await p.reload(); await p.evaluate(() => window.__universidade.irPara('percurso'));
    await abrirAc();
    await p.fill('#pc-rv-d', '2030-01-10'); await p.click('[data-es="pc-revisao"][data-v="retida"]');
    r = await reg(p); assert.equal(r.proxima, '2030-02-09');
    await p.clock.setFixedTime(new Date('2030-02-09T12:00:00')); await p.reload(); await p.evaluate(() => window.__universidade.irPara('percurso'));
    await abrirAc();
    assert.match(await p.textContent('.pc-acomp'), /prateleiras paralelas/, 'tarefa da revisão de 30 dias');
    await p.fill('#pc-rv-d', '2030-02-09'); await p.click('[data-es="pc-revisao"][data-v="retida"]');
    r = await reg(p); assert.equal(r.proxima, '2030-05-10');
    await p.clock.setFixedTime(new Date('2030-05-10T12:00:00')); await p.reload(); await p.evaluate(() => window.__universidade.irPara('percurso'));
    await abrirAc();
    assert.match(await p.textContent('.pc-acomp'), /demonstração para uma turma/, 'tarefa da revisão de 90 dias');
    await p.fill('#pc-rv-d', '2030-05-10'); await p.click('[data-es="pc-revisao"][data-v="retida"]');
    r = await reg(p);
    assert.equal(r.proxima, ''); assert.equal(r.revisoes.length, 5);
    await abrirAc();
    assert.match(await p.textContent('.pc-acomp'), /Ciclo de revisões cumprido/);
    // Revisões do piloto não entram na agenda do dia (só o percurso oficial entra)
    await p.click('#mode-switch [data-mode="estudos"]');
    assert.doesNotMatch(await p.textContent('#main-content'), /M01\.U01 \(trilha\)/);
    assert.deepEqual(erros, []);
  } finally { await nav?.close(); await srv.fechar(); }
});

test('Q: pedido de tutoria sem respostas do estudante; sem o Q a trilha funciona; recursos locais não pedem internet', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const { p, erros, externos } = await abrir(nav, srv);
    await p.click('[data-es="pc-continuar"]');
    await guardar(p, 'u01-diagnostico', 'vejo', 'FICTICIO-PRIVADO-RESPOSTA');
    await p.locator('summary', { hasText: 'Pedir ajuda ao Q' }).click();
    await p.click('[data-es="pc-pedido-q"][data-v="u01-diagnostico"]');
    const pedido = await p.evaluate(() => navigator.clipboard.readText());
    assert.match(pedido, /não dê a resposta pronta/); assert.match(pedido, /UMA pergunta orientadora por vez/); assert.match(pedido, /Etapa: Diagnóstico/);
    assert.ok(!pedido.includes('FICTICIO-PRIVADO-RESPOSTA'), 'nenhuma resposta do estudante sai sozinha');
    assert.ok(await p.evaluate(() => document.querySelector('#up-q').shadowRoot.querySelector('dialog').open), 'o Q abre');
    assert.deepEqual(externos, [], 'nada foi enviado');
    assert.deepEqual(erros, []);
    // Sem o Q: as pistas do app continuam; não há pedido ao Q
    const b = await abrir(nav, srv, { semQ: true });
    await b.p.click('[data-es="pc-continuar"]');
    assert.equal(await b.p.locator('[data-es="pc-pedido-q"]').count(), 0);
    assert.equal(await b.p.locator('[data-es="pc-pista"]').count(), 1);
    assert.deepEqual(b.externos, []); assert.deepEqual(b.erros, []);
    // Offline: todo arquivo que a trilha usa está na lista do modo offline (service worker)
    const sw = fs.readFileSync(path.join(RAIZ, 'sw.js'), 'utf8');
    for (const a of ['./conteudo/percursos/M01.U01.js', './app/percurso.js', './conteudo/complementos.js', './conteudo/materiais-decisoes.js', './app/consulta.js']) assert.ok(sw.includes(`"${a}": "`), 'offline: ' + a);
  } finally { await nav?.close(); await srv.fechar(); }
});

test('Backup e restauração levam rascunhos, blocos e pistas da v2; registros antigos e da v1 continuam', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const ini = JSON.parse(JSON.stringify(FICTICIOS));
    ini.up_universidade_v1.percursoPiloto = {
      'M01.U01@v1': { passos: { 'u01-diagnostico': { feito: '2000-01-02' } }, respostas: { 'u01-diagnostico:vejo': { original: { texto: 'FICTICIO-V1', em: '2000-01-02T10:00:00.000Z' } } }, escolhas: { 'u01-relato-causa:f1': { primeira: 'relato' } }, ajudas: [], devolutivas: [], transferencia: [], aval: {}, revisoes: [] },
      'M01.U01@v2': { passos: {}, respostas: {}, escolhas: {}, ajudas: [{ id: 'aj', passo: 'u01-aula', origem: 'Pista do app', texto: 'Pista 1 de 3: x', em: '2000-01-03T10:00:00.000Z' }], devolutivas: [], transferencia: [], aval: {}, revisoes: [],
        rascunhos: { 'u01-aula:a-recupere': { texto: 'FICTICIO-RASCUNHO', em: '2000-01-03T10:00:00.000Z' } }, blocos: { 'u01-aula': 3 }, pistas: { 'u01-aula': 1 } } };
    const { p, erros } = await abrir(nav, srv, { ini });
    const copia = await p.evaluate(async () => JSON.stringify(await window.UPBackup.criar()));
    const a = await p.evaluate(async t => (await window.UPBackup.analisar(t)).ok, copia);
    assert.equal(a, true);
    await p.evaluate(async t => { const B = window.UPBackup; localStorage.removeItem('up_universidade_v1'); B.aplicar(B.planejar(await B.analisar(t), 'substituir', localStorage), localStorage); }, copia);
    const s = await estado(p);
    assert.equal(s.percursoPiloto['M01.U01@v2'].rascunhos['u01-aula:a-recupere'].texto, 'FICTICIO-RASCUNHO');
    assert.equal(s.percursoPiloto['M01.U01@v2'].blocos['u01-aula'], 3);
    assert.equal(s.percursoPiloto['M01.U01@v1'].respostas['u01-diagnostico:vejo'].original.texto, 'FICTICIO-V1');
    await p.reload(); await p.evaluate(() => window.__universidade.irPara('percurso'));
    await p.click('.tl-nos [data-es="pc-abrir"][data-p="u01-aula"]');
    assert.match(await p.textContent('.pc-blocos'), /Bloco 4 de 8/);
    await p.evaluate(() => document.querySelectorAll('.pc-acomp details, details').forEach(d => { d.open = true; }));
    assert.equal(await p.inputValue('#pc-c-u01-aula-a-recupere'), 'FICTICIO-RASCUNHO');
    await voltar(p);
    await p.evaluate(() => document.querySelectorAll('.pc-acomp details').forEach(d => { d.open = true; }));
    assert.match(await p.textContent('.pc-acomp'), /Registros de piloto guardados \(1\)[\s\S]*Piloto v1[\s\S]*1 resposta/);
    await preservados(p);
    assert.deepEqual(erros, []);
  } finally { await nav?.close(); await srv.fechar(); }
});

test('Telas da v2 sem corte em 320, 390 e 1280 px; campos com rótulo; botões com 44 px; tabela vira fichas no celular', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const { p, erros } = await abrir(nav, srv);
    for (const largura of [320, 390, 1280]) {
      await p.setViewportSize({ width: largura, height: 844 });
      for (const passo of ['u01-diagnostico', 'u01-aula', 'u01-relato-causa', 'u01-fontes', 'u01-laboratorio', 'u01-sintese', 'u01-avaliacao']) {
        if (await p.locator('[data-es="pc-voltar"]').count()) await p.locator('[data-es="pc-voltar"]').first().click();
        await p.click(`.tl-nos [data-es="pc-abrir"][data-p="${passo}"]`);
        await p.evaluate(() => document.querySelectorAll('.pc-consulta details').forEach(d => { d.open = true; }));
        assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `sem corte lateral em ${largura}px (${passo})`);
        const semRotulo = await p.evaluate(() => [...document.querySelectorAll('#main-content textarea, #main-content input, #main-content select')]
          .filter(e => !(e.labels && e.labels.length) && !e.getAttribute('aria-label') && !e.getAttribute('placeholder')).map(e => e.id));
        assert.deepEqual(semRotulo, [], `campos sem rótulo em ${passo}`);
        const pequenos = await p.evaluate(() => [...document.querySelectorAll('#main-content .es-btn')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 40).map(b => b.textContent.trim()));
        assert.deepEqual(pequenos, [], `botões pequenos em ${passo} (${largura}px)`);
        if (largura !== 320 && ['u01-aula', 'u01-sintese'].includes(passo)) await foto(p, `09-${passo}-consulta-${largura}`);
        if (passo === 'u01-fontes') {
          // Passada de uso (22/12/2026): curadoria recolhida em "Sobre a fonte"; minutos e trecho à vista.
          assert.equal(await p.locator('.pc-mat .pc-sobre-fonte').count(), 5);
          assert.equal(await p.locator('.pc-mat .pc-sobre-fonte[open]').count(), 0, 'começa recolhido');
          assert.match(await p.locator('.pc-mat').first().textContent(), /Trecho indicado/);
          assert.match(await p.locator('.pc-sobre-fonte').first().textContent(), /Extensão conferida pela auditoria/);
        }
        if (passo === 'u01-avaliacao') assert.ok(await p.evaluate(() => parseFloat(getComputedStyle(document.querySelector('.pc-resumo')).fontSize) >= 16), 'resumo com 16 px: sem zoom ao tocar no iPhone');
        if (passo === 'u01-sintese') assert.equal(await p.evaluate(() => getComputedStyle(document.querySelector('.pc-tab thead')).display), largura === 1280 ? 'table-header-group' : 'none', 'no celular a tabela vira fichas');
      }
    }
    await p.setViewportSize({ width: 1280, height: 844 });
    await p.locator('[data-es="pc-voltar"]').first().click();
    await foto(p, '10-trilha-1280');
    assert.deepEqual(erros, []);
  } finally { await nav?.close(); await srv.fechar(); }
});

test('Guardar resposta: um toque basta em qualquer largura, mesmo no fim da página (o aviso do rascunho muda de tamanho)', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    for (const width of [320, 390, 600, 1280]) {
      const { p } = await abrir(nav, srv);
      await p.setViewportSize({ width, height: 640 });
      await p.click('[data-es="pc-continuar"]');
      const campo = p.locator('[data-es="pc-rascunho"]').last(), botao = p.locator('[data-es="pc-guardar"]').last();
      const chave = await botao.getAttribute('data-v');
      await campo.fill('FICTICIO');
      await p.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
      await botao.scrollIntoViewIfNeeded();
      const antes = (await botao.boundingBox()).y;
      await campo.evaluate(e => e.blur());
      assert.equal((await botao.boundingBox()).y, antes, `o botão não pode se mover (${width}px)`);
      await campo.focus(); await botao.click();
      assert.equal((await reg(p)).respostas[chave].original.texto, 'FICTICIO');
      await p.context().close();
    }
  } finally { if (nav) await nav.close(); await srv.fechar(); }
});
