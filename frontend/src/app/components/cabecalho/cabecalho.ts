import { Component, computed, inject, input } from '@angular/core';
import { RouterLink } from '@angular/router';

import { SessaoService } from '../../core/sessao.service';

@Component({
  selector: 'app-cabecalho',
  imports: [RouterLink],
  templateUrl: './cabecalho.html',
})
export class Cabecalho {
  private readonly sessao = inject(SessaoService);

  readonly ativo = input<'chat' | 'historico' | null>(null);

  readonly primeiroNome = computed(() => this.sessao.atual()?.nome.split(' ')[0] ?? '');

  sair(): void {
    this.sessao.sair();
  }
}
