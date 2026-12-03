import { Component, OnInit, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { firstValueFrom } from 'rxjs';

import { ApiService, mensagemDeErro } from '../../core/api.service';
import { SessaoService } from '../../core/sessao.service';

// Mesmo formato aceito pelo backend (api/schemas.py)
const FORMATO_RA = /^[A-Za-z0-9.\-]{3,20}$/;

@Component({
  imports: [FormsModule],
  selector: 'app-cadastro',
  styleUrl: './cadastro.css',
  templateUrl: './cadastro.html',
})
export class Cadastro implements OnInit {
  private readonly api = inject(ApiService);
  private readonly sessao = inject(SessaoService);
  private readonly router = inject(Router);

  ra = '';

  readonly nome = signal('');
  readonly email = signal('');
  readonly enviando = signal(false);
  readonly erro = signal<string | null>(null);

  async ngOnInit(): Promise<void> {
    const sessao = this.sessao.atual();

    if (sessao) {
      this.nome.set(sessao.nome);
      this.email.set(sessao.email);
    }
  }

  async cadastrar(): Promise<void> {
    const ra = this.ra.trim();
    this.erro.set(null);

    if (!FORMATO_RA.test(ra)) {
      this.erro.set('Informe um RA válido: de 3 a 20 letras ou números.');
      return;
    }

    this.enviando.set(true);

    try {
      await firstValueFrom(this.api.concluirCadastro(ra));
      await this.sessao.carregar(true);
      await this.router.navigate(['/home'], { replaceUrl: true });
    } catch (erro) {
      this.erro.set(mensagemDeErro(erro));
      this.enviando.set(false);
    }
  }

  sair(): void {
    this.sessao.sair();
  }
}
