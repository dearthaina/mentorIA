
import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';

import { HistoricoVazio } from '../../components/historico-vazio/historico-vazio';
import { Cabecalho } from '../../components/cabecalho/cabecalho';
import { ApiService, Conversa, mensagemDeErro } from '../../core/api.service';

const UM_DIA = 24 * 60 * 60 * 1000;

@Component({
  selector: 'app-historico',
  standalone: true,
  imports: [HistoricoVazio, Cabecalho, RouterLink],
  templateUrl: './historico.html',
  styleUrl: './historico.css',
})
export class Historico implements OnInit {
  private readonly api = inject(ApiService);
  private readonly router = inject(Router);

  readonly conversas = signal<Conversa[]>([]);
  readonly carregando = signal(true);
  readonly erro = signal<string | null>(null);

  readonly semConversas = computed(
    () => !this.carregando() && !this.erro() && this.conversas().length === 0,
  );

  async ngOnInit(): Promise<void> {
    try {
      this.conversas.set(await firstValueFrom(this.api.listarConversas()));
    } catch (erro) {
      this.erro.set(mensagemDeErro(erro));
    } finally {
      this.carregando.set(false);
    }
  }

  iniciarNovaConversa() {
    this.router.navigate(['/chat']);
  }

  nomesDocumentos(conversa: Conversa): string {
    return conversa.documentos.map((documento) => documento.nome_arquivo).join(', ');
  }

  recente(conversa: Conversa): boolean {
    const data = this.paraData(conversa.data_atualizacao);
    return !!data && Date.now() - data.getTime() < UM_DIA;
  }

  formatarData(valor: string | null): string {
    const data = this.paraData(valor);

    if (!data) {
      return '';
    }

    const hora = data.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
    const hoje = new Date();
    const ontem = new Date(hoje.getTime() - UM_DIA);

    if (data.toDateString() === hoje.toDateString()) {
      return `Hoje, ${hora}`;
    }

    if (data.toDateString() === ontem.toDateString()) {
      return `Ontem, ${hora}`;
    }

    return `${data.toLocaleDateString('pt-BR', { day: '2-digit', month: 'short' })}, ${hora}`;
  }

  // O banco grava em UTC sem fuso ("2026-12-02T23:33:49"); tratamos como UTC.
  private paraData(valor: string | null): Date | null {
    if (!valor) {
      return null;
    }

    const temFuso = /[zZ]|[+-]\d{2}:?\d{2}$/.test(valor);
    const data = new Date(temFuso ? valor : `${valor}Z`);

    return Number.isNaN(data.getTime()) ? null : data;
  }
}
