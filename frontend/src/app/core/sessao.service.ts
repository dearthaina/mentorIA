import { Injectable, inject, signal } from '@angular/core';
import { HttpErrorResponse } from '@angular/common/http';
import { Router, UrlTree } from '@angular/router';
import { firstValueFrom } from 'rxjs';

import { ApiService, Sessao } from './api.service';
import { SupabaseService } from './supabase.service';

/** Guarda o resultado de GET /me e centraliza login/logout. */
@Injectable({ providedIn: 'root' })
export class SessaoService {
  private readonly api = inject(ApiService);
  private readonly supabase = inject(SupabaseService);
  private readonly router = inject(Router);

  readonly atual = signal<Sessao | null>(null);

  async carregar(forcar = false): Promise<Sessao> {
    const emCache = this.atual();

    if (emCache && !forcar) {
      return emCache;
    }

    const sessao = await firstValueFrom(this.api.me());
    this.atual.set(sessao);
    return sessao;
  }

  async sair(motivo?: 'dominio' | 'sessao' | 'api'): Promise<void> {
    this.atual.set(null);
    await this.supabase.sair();
    await this.router.navigate(['/login'], { queryParams: motivo ? { erro: motivo } : {} });
  }

  /**
   * Decide para onde o aluno vai depois do login.
   * - sem login              -> /login
   * - e-mail fora do domínio -> logout e /login?erro=dominio
   * - sem RA                 -> /cadastro
   * - tudo certo             -> null (pode seguir)
   */
  async destino(): Promise<UrlTree | 'cadastro' | null> {
    if (!(await this.supabase.sessao())) {
      return this.router.parseUrl('/login');
    }

    try {
      const sessao = await this.carregar();
      return sessao.cadastrado ? null : 'cadastro';
    } catch (erro) {
      const status = erro instanceof HttpErrorResponse ? erro.status : -1;
      const motivo = status === 403 ? 'dominio' : status === 401 ? 'sessao' : 'api';

      this.atual.set(null);

      if (motivo !== 'api') {
        await this.supabase.sair();
      }

      return this.router.parseUrl(`/login?erro=${motivo}`);
    }
  }
}
