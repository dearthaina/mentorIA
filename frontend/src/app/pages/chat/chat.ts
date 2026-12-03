import {
  Component,
  ElementRef,
  OnDestroy,
  OnInit,
  computed,
  inject,
  signal,
  viewChild,
} from '@angular/core';
import { Location } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { Subscription, firstValueFrom } from 'rxjs';
import { marked } from 'marked';

import { Cabecalho } from '../../components/cabecalho/cabecalho';
import {
  ApiService,
  Conversa,
  Fonte,
  Mensagem,
  mensagemDeErro,
} from '../../core/api.service';

// Mesmos limites do backend (api/services/conversa_service.py)
const TAMANHO_MAXIMO_MB = 20;
const MAXIMO_ARQUIVOS = 5;

interface MensagemTela extends Mensagem {
  html?: string;
  fontes?: Fonte[];
}

@Component({
  selector: 'app-chat',
  imports: [FormsModule, RouterLink, Cabecalho],
  templateUrl: './chat.html',
  styleUrl: './chat.css',
})
export class Chat implements OnInit, OnDestroy {
  private readonly api = inject(ApiService);
  private readonly rota = inject(ActivatedRoute);
  private readonly location = inject(Location);
  private readonly router = inject(Router);
  private inscricao?: Subscription;

  private readonly areaMensagens = viewChild<ElementRef<HTMLElement>>('areaMensagens');

  pergunta = '';

  readonly conversa = signal<Conversa | null>(null);
  readonly mensagens = signal<MensagemTela[]>([]);
  readonly selectedFiles = signal<File[]>([]);

  readonly carregando = signal(false);
  readonly processando = signal(false);
  readonly pensando = signal(false);
  readonly erro = signal<string | null>(null);

  readonly ocupado = computed(() => this.carregando() || this.processando() || this.pensando());

  readonly status = computed(() => {
    if (this.processando()) return 'Processando';
    if (this.pensando()) return 'Pensando';
    return this.conversa() ? 'Pronta' : 'Aguardando PDF';
  });

  readonly placeholder = computed(() =>
    this.conversa()
      ? 'Pergunte algo sobre o material...'
      : this.selectedFiles().length
        ? 'Escreva sua primeira pergunta (opcional) e envie...'
        : 'Anexe documentos PDF para iniciar...',
  );

  ngOnInit(): void {
    this.inscricao = this.rota.paramMap.subscribe((parametros) => {
      const id = Number(parametros.get('id'));

      if (id) {
        this.carregarConversa(id);
      } else {
        this.conversa.set(null);
        this.mensagens.set([]);
      }
    });
  }

  ngOnDestroy(): void {
    this.inscricao?.unsubscribe();
  }

  private async carregarConversa(id: number): Promise<void> {
    this.carregando.set(true);
    this.erro.set(null);

    try {
      const [conversa, mensagens] = await Promise.all([
        firstValueFrom(this.api.buscarConversa(id)),
        firstValueFrom(this.api.listarMensagens(id)),
      ]);

      this.conversa.set(conversa);
      this.mensagens.set(mensagens.map((m) => this.paraTela(m)));
      this.rolarParaFim();
    } catch (erro) {
      this.erro.set(mensagemDeErro(erro));
    } finally {
      this.carregando.set(false);
    }
  }

  novaConversa(): void {
    // Veio de /chat/:id pela rota: o router troca de rota e recria a tela limpa
    if (this.rota.snapshot.paramMap.get('id')) {
      this.router.navigate(['/chat']);
      return;
    }

    // Já está na rota /chat (o router ignora navegar para a mesma URL): limpa na mão
    this.conversa.set(null);
    this.mensagens.set([]);
    this.selectedFiles.set([]);
    this.pergunta = '';
    this.erro.set(null);
    this.carregando.set(false);
    this.processando.set(false);
    this.pensando.set(false);

    // Conversa criada nesta tela trocou a URL para /chat/:id via replaceState
    if (this.location.path() !== '/chat') {
      this.location.replaceState('/chat');
    }
  }

  // ---------- arquivos ----------

  formatFileSize(size: number): string {
    return (size / (1024 * 1024)).toFixed(2) + ' MB';
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const arquivos = Array.from(input.files ?? []);
    input.value = '';

    if (!arquivos.length) {
      return;
    }

    const pdfs = arquivos.filter(
      (arquivo) => arquivo.type === 'application/pdf' || arquivo.name.toLowerCase().endsWith('.pdf'),
    );
    const validos = pdfs.filter((arquivo) => arquivo.size <= TAMANHO_MAXIMO_MB * 1024 * 1024);

    const avisos: string[] = [];

    if (pdfs.length < arquivos.length) {
      avisos.push('Apenas arquivos PDF são permitidos.');
    }

    if (validos.length < pdfs.length) {
      avisos.push(`Cada PDF pode ter no máximo ${TAMANHO_MAXIMO_MB} MB.`);
    }

    const todos = [...this.selectedFiles(), ...validos];

    if (todos.length > MAXIMO_ARQUIVOS) {
      avisos.push(`Envie no máximo ${MAXIMO_ARQUIVOS} PDFs por conversa.`);
    }

    this.selectedFiles.set(todos.slice(0, MAXIMO_ARQUIVOS));
    this.erro.set(avisos.length ? avisos.join(' ') : null);
  }

  removeFile(index: number): void {
    this.selectedFiles.update((arquivos) => arquivos.filter((_, i) => i !== index));
  }

  // ---------- envio ----------

  aoPressionarEnter(evento: Event): void {
    const teclado = evento as KeyboardEvent;

    if (teclado.shiftKey || teclado.isComposing) {
      return;
    }

    evento.preventDefault();
    this.enviar();
  }

  async enviar(): Promise<void> {
    if (this.ocupado()) {
      return;
    }

    this.erro.set(null);
    const pergunta = this.pergunta.trim();

    if (!this.conversa()) {
      if (!this.selectedFiles().length) {
        this.erro.set('Anexe pelo menos um PDF para iniciar a conversa.');
        return;
      }

      const criada = await this.criarConversa();

      if (!criada || !pergunta) {
        return;
      }
    }

    if (pergunta) {
      await this.perguntar(pergunta);
    }
  }

  private async criarConversa(): Promise<boolean> {
    this.processando.set(true);

    try {
      const conversa = await firstValueFrom(this.api.criarConversa(this.selectedFiles()));

      this.conversa.set(conversa);
      this.mensagens.set([]);
      this.selectedFiles.set([]);
      // Atualiza a URL sem recriar a tela, para o aluno poder voltar depois
      this.location.replaceState(`/chat/${conversa.id_conversa}`);
      return true;
    } catch (erro) {
      this.erro.set(mensagemDeErro(erro));
      return false;
    } finally {
      this.processando.set(false);
    }
  }

  private async perguntar(pergunta: string): Promise<void> {
    const conversa = this.conversa();

    if (!conversa) {
      return;
    }

    // Mostra a pergunta na hora, antes da resposta chegar
    const provisoria: MensagemTela = {
      id_mensagem: -Date.now(),
      origem: 'usuario',
      conteudo: pergunta,
      data_envio: null,
    };

    this.mensagens.update((lista) => [...lista, provisoria]);
    this.pergunta = '';
    this.pensando.set(true);
    this.rolarParaFim();

    try {
      const resposta = await firstValueFrom(this.api.perguntar(conversa.id_conversa, pergunta));

      this.mensagens.update((lista) => [
        ...lista.filter((m) => m !== provisoria),
        this.paraTela(resposta.pergunta),
        { ...this.paraTela(resposta.resposta), fontes: resposta.fontes },
      ]);
    } catch (erro) {
      // Devolve o texto ao campo para o aluno tentar de novo
      this.mensagens.update((lista) => lista.filter((m) => m !== provisoria));
      this.pergunta = pergunta;
      this.erro.set(mensagemDeErro(erro));
    } finally {
      this.pensando.set(false);
      this.rolarParaFim();
    }
  }

  // ---------- exibição ----------

  private paraTela(mensagem: Mensagem): MensagemTela {
    if (mensagem.origem !== 'ia') {
      return mensagem;
    }

    // O Angular sanitiza o HTML ao usar [innerHTML]
    return { ...mensagem, html: marked.parse(mensagem.conteudo, { async: false }) };
  }

  paginasPorDocumento(fontes: Fonte[]): string {
    const grupos = new Map<string, number[]>();

    for (const fonte of fontes) {
      const paginas = grupos.get(fonte.documento) ?? [];

      if (!paginas.includes(fonte.pagina)) {
        paginas.push(fonte.pagina);
      }

      grupos.set(fonte.documento, paginas);
    }

    return [...grupos.entries()]
      .map(([documento, paginas]) => `${documento} (p. ${paginas.sort((a, b) => a - b).join(', ')})`)
      .join(' · ');
  }

  private rolarParaFim(): void {
    setTimeout(() => {
      const area = this.areaMensagens()?.nativeElement;
      area?.scrollTo({ top: area.scrollHeight, behavior: 'smooth' });
    });
  }
}
