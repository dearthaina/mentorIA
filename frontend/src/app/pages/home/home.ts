import { Component, computed, inject } from '@angular/core';
import { RouterLink } from '@angular/router';

import { SessaoService } from '../../core/sessao.service';

@Component({
  imports: [RouterLink],
  selector: 'app-home',
  styleUrl: './home.css',
  templateUrl: './home.html',
})
export class Home {
  private readonly sessao = inject(SessaoService);

  readonly primeiroNome = computed(() => this.sessao.atual()?.nome.split(' ')[0] ?? '');

  sair(): void {
    this.sessao.sair();
  }
}
