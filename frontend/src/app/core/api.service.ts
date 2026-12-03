import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

export interface Usuario {
  id_usuario: number;
  ra: string;
  nome: string;
  email: string;
}

export interface Sessao {
  cadastrado: boolean;
  email: string;
  nome: string;
  usuario: Usuario | null;
}

export interface Documento {
  id_documento: number;
  nome_arquivo: string;
  data_upload: string | null;
}

export interface Conversa {
  id_conversa: number;
  titulo: string;
  data_criacao: string | null;
  data_atualizacao: string | null;
  documentos: Documento[];
}

export interface Mensagem {
  id_mensagem: number;
  origem: 'usuario' | 'ia';
  conteudo: string;
  data_envio: string | null;
}

export interface Fonte {
  id_documento: number;
  documento: string;
  pagina: number;
  similaridade: number;
}

export interface Resposta {
  pergunta: Mensagem;
  resposta: Mensagem;
  fontes: Fonte[];
}

/** Chamadas à API FastAPI. O token é anexado pelo authInterceptor. */
@Injectable({ providedIn: 'root' })
export class ApiService {
  private readonly http = inject(HttpClient);
  private readonly url = environment.apiUrl;

  me(): Observable<Sessao> {
    return this.http.get<Sessao>(`${this.url}/me`);
  }

  concluirCadastro(ra: string): Observable<Usuario> {
    return this.http.post<Usuario>(`${this.url}/me/cadastro`, { ra });
  }

  listarConversas(): Observable<Conversa[]> {
    return this.http.get<Conversa[]>(`${this.url}/conversas`);
  }

  buscarConversa(id: number): Observable<Conversa> {
    return this.http.get<Conversa>(`${this.url}/conversas/${id}`);
  }

  criarConversa(arquivos: File[]): Observable<Conversa> {
    const dados = new FormData();
    arquivos.forEach((arquivo) => dados.append('arquivos', arquivo, arquivo.name));
    return this.http.post<Conversa>(`${this.url}/conversas`, dados);
  }

  listarMensagens(id: number): Observable<Mensagem[]> {
    return this.http.get<Mensagem[]>(`${this.url}/conversas/${id}/mensagens`);
  }

  perguntar(id: number, pergunta: string): Observable<Resposta> {
    return this.http.post<Resposta>(`${this.url}/conversas/${id}/perguntas`, { pergunta });
  }
}

/** Converte erros da API em uma frase para o aluno. */
export function mensagemDeErro(erro: unknown): string {
  if (erro instanceof HttpErrorResponse) {
    if (erro.status === 0) {
      return 'Não foi possível conectar ao servidor do MentorIA. Verifique se a API está rodando.';
    }

    const detalhe = erro.error?.detail;

    if (typeof detalhe === 'string') {
      return detalhe;
    }

    if (detalhe && typeof detalhe === 'object' && 'mensagem' in detalhe) {
      return String(detalhe.mensagem);
    }

    if (erro.status === 422) {
      return 'Os dados enviados são inválidos.';
    }
  }

  if (erro instanceof Error && erro.message) {
    return erro.message;
  }

  return 'Ocorreu um erro inesperado. Tente novamente.';
}
