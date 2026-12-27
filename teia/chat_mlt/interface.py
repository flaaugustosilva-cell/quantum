import sys
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from laboratorio import Laboratorio
from chat import consultar, registro, montar, UNIDADE
from catalogo import VERSAO_MLT, APROVADAS, cabecalho

FONTE = 'Segoe UI' if sys.platform == 'win32' else 'DejaVu Sans'
AZUL = '#12344a'
VERDE = '#076c63'
FUNDO = '#f0f5f6'
BRANCO = '#ffffff'
TEXTO = '#425d70'


def botao(pai, nome, acao, cor=BRANCO, letra=AZUL):
    return tk.Button(pai, text=nome, command=acao, bg=cor, fg=letra,
                     activebackground='#cdeae4', activeforeground=AZUL,
                     relief='flat', padx=11, pady=6, cursor='hand2')


class Chat:
    def __init__(self, raiz, motor):
        self.raiz, self.motor, self.itens = raiz, motor, []
        raiz.title(f'Quantum  •  Chat experimental MLT {VERSAO_MLT}')
        raiz.geometry('950x760')
        raiz.minsize(820, 560)
        raiz.configure(bg=FUNDO)
        raiz.option_add('*Font', (FONTE,10))
        topo = tk.Frame(raiz, bg=AZUL, padx=22, pady=14)
        topo.pack(fill='x')
        self.cabecalho = tk.Label(topo, text=cabecalho(max(APROVADAS)), font=(FONTE, 14, 'bold'),
                 bg=AZUL, fg=BRANCO)
        self.cabecalho.pack(side='left')
        tk.Label(topo, text='●  Offline    •    Sem IA externa', bg=AZUL, fg='#97e9d5').pack(side='right')
        base = tk.Frame(raiz, bg=FUNDO, padx=20, pady=12)
        base.pack(fill='both', expand=True)
        linha = tk.Frame(base, bg=FUNDO)
        linha.pack(fill='x')
        tk.Label(linha, text=UNIDADE+'   /   Percepção, observação e interpretação',
                 font=(FONTE, 12, 'bold'), bg=FUNDO, fg=AZUL).pack(side='left')
        botao(linha, 'Ler aula', self.ler).pack(side='right')
        self.lab = Laboratorio(self,base)
        rodape = tk.Frame(base, bg=FUNDO)
        rodape.pack(side='bottom', fill='x', pady=(10,0))
        self.estado = tk.Label(rodape, text='Somente nesta sessão', bg=FUNDO, fg=TEXTO)
        self.estado.pack(side='left')
        botao(rodape,'Limpar',self.limpar).pack(side='right')
        botao(rodape,'Exportar avaliações',self.exportar).pack(side='right', padx=6)
        self.comparar = tk.BooleanVar()
        tk.Checkbutton(rodape,text='Comparar versões',variable=self.comparar,
                       bg=FUNDO,fg=AZUL).pack(side='right')
        barra = tk.Frame(base, bg=BRANCO, padx=7, pady=7)
        barra.pack(side='bottom', fill='x')
        self.campo = tk.Entry(barra, relief='flat', fg=AZUL, font=(FONTE,12))
        self.campo.pack(side='left',fill='x',expand=True,padx=8)
        self.campo.bind('<Return>',self.enviar)
        botao(barra,'Perguntar  →',self.enviar,VERDE,BRANCO).pack(side='right')
        self.painel = ScrolledText(base, wrap='word', bg=BRANCO, fg=AZUL, relief='flat',
                                   padx=18, pady=14, font=(FONTE,11), spacing2=3)
        self.painel.pack(fill='both',expand=True,pady=10)
        for tag,cor,tamanho in [('titulo',AZUL,16),('info',TEXTO,10),('nome',VERDE,10)]:
            self.painel.tag_configure(tag, foreground=cor,
                font=(FONTE, tamanho, 'normal' if tag=='info' else 'bold'),spacing1=5,spacing3=4)
        self.inicio()
        raiz.protocol('WM_DELETE_WINDOW',self.fechar)

    def linha(self, texto, tag=''):
        self.painel.insert('end', texto+'\n',tag)

    def inserir(self, controle):
        self.painel.window_create('end',window=controle)
        self.linha('')

    def inicio(self):
        p = self.painel
        p.configure(state='normal')
        self.linha('Como compreendemos a realidade?', 'titulo')
        self.linha('O MLT seleciona trechos do caderno. Cada pergunta é independente.\nSe faltar uma resposta, o chat sinaliza a lacuna. Só exemplos revisados alimentam a sugestão local.', 'info')
        self.linha('\nPARA COMEÇAR', 'nome')
        self.linha('Ao pôr do sol, o que você observa e o que conclui? Pense primeiro.\nDepois, escolha uma pergunta ou escreva a sua.\n')
        for q in ('Qual a diferença entre percepção e interpretação?',
                  'Por que o Sol parece se mover no horizonte?', 'O que é a realidade?'):
            self.inserir(botao(p,q,lambda q=q:self.sugerir(q),'#e6f5f1',VERDE))
        p.configure(state='disabled')
        self.campo.focus_set()

    def sugerir(self,q):
        self.campo.delete(0,'end')
        self.campo.insert(0,q)
        self.campo.focus_set()

    def enviar(self,event=None):
        q = self.campo.get().strip()
        if not q:
            return
        try:
            anterior = self.lab.versao.get()==133
            respostas = [consultar(self.motor,q,anterior)]
            if self.comparar.get():
                respostas.append(consultar(self.motor,q,not anterior))
        except Exception as erro:
            messagebox.showerror('Consulta interrompida',str(erro))
            return
        self.campo.delete(0,'end')
        p=self.painel
        p.configure(state='normal')
        self.linha('\nVOCÊ','nome')
        self.linha(q)
        for r in respostas:
            self.itens.append(r)
            self.linha(f"{r['modelo']}    ·    {r['ms']} ms", 'nome')
            if not r['trechos']:
                self.linha('Sem resposta. O modelo não selecionou trecho para esta pergunta.', 'info')
            for t in r['trechos']:
                self.linha(f"{t['titulo']}   ·   {UNIDADE}   /   Caderno, linha {t['linha']}", 'info')
                self.linha(t['texto'])
                if t['linha']==22:
                    self.linha('Nota do caderno • O exemplo ilustra uma interpretação equivocada. Veja a linha 26.', 'info')
            self.avaliar(r)
            self.lab.registrar(r)
        self.lab.sugerir(q)
        p.configure(state='disabled')
        p.see('end')
        self.campo.focus_set()

    def avaliar(self,r):
        f=tk.Frame(self.painel,bg=BRANCO,pady=6)
        botoes={}
        def marcar(valor):
            r['avaliacao']='' if r['avaliacao']==valor else valor
            for nome,b in botoes.items():
                ativo=nome==r['avaliacao']
                b.configure(bg=VERDE if ativo else FUNDO,fg=BRANCO if ativo else AZUL)
            self.atualizar(r)
        for nome in ('Correta','Parcial','Incorreta','Não compreendeu'):
            b=botao(f,nome,lambda nome=nome:marcar(nome),FUNDO)
            b.pack(side='left',padx=2)
            botoes[nome]=b
        def corrigir():
            from tkinter.simpledialog import askstring
            valor=askstring('Correção pessoal','O que faltou ou deveria mudar? Evite dados pessoais.',
                            initialvalue=r['correcao'],parent=self.raiz)
            if valor is not None:
                r['correcao']=valor.strip()
                editar.configure(text='Editar correção' if r['correcao'] else 'Corrigir')
                self.atualizar(r)
        editar=botao(f,'Corrigir',corrigir)
        editar.pack(side='left')
        self.inserir(f)

    def atualizar(self,r):
        self.lab.registrar(r,alterar=True)
        n=sum(bool(r['avaliacao'] or r['correcao']) for r in self.itens)
        self.estado.configure(text=f'{n} de {len(self.itens)} avaliadas')

    def exportar(self):
        if not any(r['avaliacao'] or r['correcao'] for r in self.itens):
            messagebox.showinfo('Avaliações','Avalie ou corrija uma resposta primeiro.')
            return
        try:
            texto = registro(self.itens)
        except ValueError as erro:
            messagebox.showwarning('Exportação recusada', str(erro))
            return
        previa = tk.Toplevel(self.raiz)
        previa.title('Avaliações em texto legível • não usar como treino')
        previa.transient(self.raiz)
        previa.grab_set()
        botao(previa,'Cancelar',previa.destroy).pack(side='bottom')
        botao(previa,'Salvar em pasta privada',lambda:self.salvar(previa,texto),VERDE,BRANCO).pack(side='bottom')
        painel = ScrolledText(previa,wrap='word')
        painel.pack(fill='both',expand=True)
        painel.insert('end',texto)
        painel.configure(state='disabled')

    def salvar(self,previa,texto):
        previa.destroy()
        nome=filedialog.asksaveasfilename(defaultextension='.json',initialfile='avaliacoes-mlt.json',
                                          filetypes=[('JSON','*.json')])
        if nome:
            try:
                with Path(nome).open('x',encoding='utf-8') as arq:
                    arq.write(texto)
            except FileExistsError:
                messagebox.showerror('Arquivo existente','Escolha um novo nome para preservar a cópia anterior.')
            except OSError as erro:
                messagebox.showerror('Falha ao salvar',str(erro))
            else:
                self.estado.configure(text='Cópia salva no PC')

    def ler(self):
        janela=tk.Toplevel(self.raiz)
        janela.title('Caderno • M01.U01')
        texto=ScrolledText(janela, wrap='word',font=(FONTE,11),padx=18,pady=18,fg=AZUL)
        texto.pack(expand=True,fill='both')
        b=self.motor.b
        for titulo,(linha,trecho) in zip(b.titulos,b.textos):
            texto.insert('end',f'{linha}   {titulo}\n{trecho}\n\n')
            if linha==22:
                texto.insert('end','Nota de estudo • O exemplo acima é uma interpretação equivocada. Veja a linha 26.\n\n')
        texto.configure(state='disabled')

    def confirmar(self):
        return not self.itens or messagebox.askyesno('Descartar a sessão?',
               'As perguntas e avaliações em memória serão descartadas. O diário local e as cópias exportadas permanecem.')

    def limpar(self):
        if self.confirmar():
            self.lab.parar()
            self.itens.clear()
            self.painel.configure(state='normal')
            self.painel.delete('1.0','end')
            self.campo.delete(0,'end')
            self.estado.configure(text='Somente nesta sessão')
            self.inicio()

    def fechar(self):
        if self.confirmar():
            if self.lab.diario:
                self.lab.diario.db.close()
            self.raiz.destroy()


def iniciar():
    raiz=tk.Tk()
    try:
        Chat(raiz,montar())
    except Exception as erro:
        messagebox.showerror('O MLT não iniciou',str(erro))
        raiz.destroy()
        return
    raiz.mainloop()
