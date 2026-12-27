"""Revisão local, seleção de exemplos e teste de uma sugestão adicional."""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from memoria_mlt import abrir, Classificador, validar
from catalogo import APROVADAS

ERROS = (ValueError, OSError, sqlite3.Error)


class Laboratorio:
    def __init__(self, chat, base):
        self.chat = chat
        self.diario = None
        self.gravando = False
        self.ids = {}
        self.extra = None
        self.fontes = {linha:(titulo,texto) for titulo,(linha,texto)
                       in zip(chat.motor.b.titulos, chat.motor.b.textos)}
        self.versao = tk.IntVar(value=max(APROVADAS))
        faixa = ttk.Frame(base, padding=5)
        faixa.pack(fill='x', pady=5)
        ttk.Label(faixa,text='Versão local').pack(side='left')
        for v in reversed(APROVADAS):
            ttk.Radiobutton(faixa,text='v'+str(v),variable=self.versao,value=v,
                            command=self.trocar).pack(side='left',padx=4)
        self.coleta = ttk.Button(faixa,text='Coleta desligada',command=self.alternar)
        self.coleta.pack(side='right')
        ttk.Button(faixa,text='Histórico e treino',command=self.revisar).pack(side='right',padx=8)
        self.aviso = ttk.Label(faixa,text='')
        self.aviso.pack(side='left',padx=4)

    def trocar(self):
        self.chat.cabecalho.configure(text='QUANTUM   /   MLT v'+str(self.versao.get()))

    def conectar(self):
        if self.diario is None:
            if not messagebox.askyesno('Abrir diário privado?',
                    'Abrir ou criar ~/.quantum-mlt/estudo.sqlite3 no seu perfil? '
                    'Arquivo local sem criptografia própria. Não use perfil compartilhado ou sincronizado. '
                    'No Windows, o acesso depende das permissões do seu perfil. Nenhum envio externo.'):
                return False
            try:
                self.diario = abrir()
            except ERROS as erro:
                messagebox.showerror('Diário indisponível',str(erro))
                return False
        return True

    def parar(self):
        self.gravando = False
        self.ids.clear()
        self.coleta.configure(text='Coleta desligada')

    def alternar(self):
        if self.gravando:
            self.parar()
        elif self.conectar() and messagebox.askyesno('Ligar coleta só nesta janela?',
                'Guardar a partir de agora perguntas, trechos, versão, tempo, avaliações e correções '
                'no diário local até desligar ou fechar? O filtro pode falhar. Não digite segredos '
                'ou dados pessoais. Nada entra em treino sem revisão.'):
            self.gravando = True
            self.coleta.configure(text='Coleta ligada • Parar')

    def registrar(self, r, alterar=False):
        if not self.gravando:
            return
        try:
            if alterar:
                if id(r) in self.ids:
                    self.diario.anotar(self.ids[id(r)],r['avaliacao'],r['correcao'])
            else:
                self.ids[id(r)] = self.diario.guardar(r)
        except ERROS as erro:
            self.parar()
            messagebox.showwarning('Coleta interrompida',str(erro))

    def sugerir(self, pergunta):
        if self.extra is None:
            return
        try:
            if self.extra.origem != tuple(self.diario.exemplos('treino')):
                self.desativar()
                self.chat.linha('Exemplos alterados. Treine de novo para usar a sugestão local.', 'info')
                return
        except ERROS:
            self.desativar()
            return
        n = self.extra.prever(pergunta)
        self.chat.linha('EXPERIMENTO LOCAL  /  EXEMPLOS APROVADOS','nome')
        if n is None:
            self.chat.linha('Sem sugestão adicional.', 'info')
        else:
            titulo,texto = self.fontes[n]
            self.chat.linha(f'{titulo} • linha {n}. {texto}')

    def desativar(self):
        self.extra = None
        self.aviso.configure(text='')

    def revisar(self):
        if not self.conectar():
            return
        d = self.diario
        w = tk.Toplevel(self.chat.raiz)
        w.title('Quantum • Diário local e revisão')
        w.geometry('830x650')
        w.transient(self.chat.raiz)
        w.grab_set()
        corpo = ttk.Frame(w,padding=14)
        corpo.pack(fill='both',expand=True)
        ttk.Label(corpo,text='Histórico local   /   M01.U01 • horário UTC').pack(anchor='w')
        lista = tk.Listbox(corpo,height=6,exportselection=False)
        lista.pack(fill='both',expand=True)
        detalhe = tk.Text(corpo,height=5,wrap='word')
        detalhe.pack(fill='x',pady=5)
        historico = []
        def ver(event=None):
            if not lista.curselection():
                return
            _,_,r = historico[lista.curselection()[0]]
            texto = '\n'.join(t['texto'] for t in r['trechos']) or 'Sem resposta'
            detalhe.configure(state='normal')
            detalhe.delete('1.0','end')
            detalhe.insert('end',f"{r['pergunta']}\n{texto}\n{r['avaliacao']} • {r['correcao']}")
            detalhe.configure(state='disabled')
        lista.bind('<<ListboxSelect>>',ver)
        barra = ttk.Frame(corpo)
        barra.pack(fill='x')
        ttk.Label(corpo,text='Reescreva sem dados pessoais e escolha o trecho correto. Use perguntas inéditas para a prova.').pack(anchor='w',pady=(12,3))
        pergunta = ttk.Entry(corpo)
        pergunta.pack(fill='x')
        linhas = list(self.fontes)
        trecho = ttk.Combobox(corpo, state='readonly',values=[
            f'{n} • {titulo}' for n,(titulo,_) in self.fontes.items()])
        trecho.pack(fill='x',pady=5)
        acoes = ttk.Frame(corpo)
        acoes.pack(fill='x')
        exemplos = tk.Listbox(corpo,height=5,exportselection=False)
        exemplos.pack(fill='both',expand=True,pady=6)
        pares = []
        fim = ttk.Frame(corpo)
        fim.pack(fill='x')
        def atualizar():
            historico[:] = d.listar()
            lista.delete(0,'end')
            for _,data,r in historico:
                lista.insert('end',f"{data}  {r['modelo']}  {r['avaliacao']}  {r['pergunta']}")
            detalhe.configure(state='normal')
            detalhe.delete('1.0','end')
            detalhe.configure(state='disabled')
            pares.clear()
            exemplos.delete(0,'end')
            for uso in ('treino','prova'):
                for q,n in d.exemplos(uso):
                    pares.append(q)
                    exemplos.insert('end',f'{uso.upper()}  •  linha {n}  •  {q}')
        def selecionar():
            if not lista.curselection():
                raise ValueError('Selecione uma pergunta do histórico.')
            return historico[lista.curselection()[0]]
        def copiar():
            q = selecionar()[2]['pergunta']
            pergunta.delete(0,'end')
            pergunta.insert(0,q)
        def excluir():
            i,_,r = selecionar()
            if messagebox.askyesno('Excluir este turno?',r['pergunta']+
                        '\nOs exemplos aprovados e arquivos exportados são separados.',parent=w):
                d.excluir(i)
                self.ids = {k:v for k,v in self.ids.items() if v!=i}
                atualizar()
        def aprovar(uso):
            q = pergunta.get().strip()
            validar(q)
            if trecho.current()<0:
                raise ValueError('Escolha o trecho correto da aula.')
            n = linhas[trecho.current()]
            if messagebox.askyesno('Autorizar para '+uso+'?',q+'\n\n'+self.fontes[n][1]+
                    '\n\nConfirma que o exemplo está correto e livre de dados pessoais?',parent=w):
                d.aprovar(q,n,uso,linhas)
                self.desativar()
                pergunta.delete(0,'end')
                trecho.set('')
                atualizar()
        def retirar():
            if not exemplos.curselection():
                raise ValueError('Selecione um exemplo.')
            q = pares[exemplos.curselection()[0]]
            if messagebox.askyesno('Retirar este exemplo?',q,parent=w):
                d.retirar(q)
                self.desativar()
                atualizar()
        def treinar():
            treino, prova = d.exemplos('treino'), d.exemplos('prova')
            if not treino or not prova:
                raise ValueError('Aprove ao menos um exemplo de treino e uma pergunta inédita de prova.')
            candidato = Classificador(treino)
            acertos = sum(candidato.prever(q)==n for q,n in prova)
            msg = (f'{len(treino)} exemplos de treino. Acertos na prova: {acertos}/{len(prova)}. '
                   'Repetir a mesma prova pode superestimar o desempenho. O MLT permanece intacto. '
                   'Mostrar a sugestão por semelhança em separado até fechar a janela?')
            if not acertos:
                self.desativar()
                messagebox.showinfo('Sem acertos',f'0/{len(prova)} na prova. Sugestões desativadas.',parent=w)
            elif messagebox.askyesno('Resultado do classificador local',msg,parent=w):
                self.extra = candidato
                self.aviso.configure(text='Sugestão local ativa')
        def exportar():
            texto = d.exportar_treino()
            nome = filedialog.asksaveasfilename(parent=w,defaultextension='.jsonl',
                      title='Salvar só treino aprovado em pasta privada',initialfile='treino-mlt.jsonl')
            if nome:
                with Path(nome).open('x',encoding='utf-8') as arq:
                    arq.write(texto)
        def botao(pai,titulo,funcao):
            def executar():
                try:
                    funcao()
                except ERROS as erro:
                    messagebox.showerror('Operação interrompida',str(erro),parent=w)
            ttk.Button(pai,text=titulo,command=executar).pack(side='left',padx=2)
        botao(barra,'Revisar pergunta',copiar)
        botao(barra,'Excluir turno',excluir)
        botao(acoes,'Aprovar para treino',lambda:aprovar('treino'))
        botao(acoes,'Reservar para prova',lambda:aprovar('prova'))
        botao(fim,'Retirar exemplo',retirar)
        botao(fim,'Treinar e testar',treinar)
        botao(fim,'Desativar sugestão',self.desativar)
        botao(fim,'Exportar treino',exportar)
        botao(fim,'Voltar',w.destroy)
        atualizar()
