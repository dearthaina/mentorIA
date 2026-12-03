import { Injectable, PLATFORM_ID, inject } from '@angular/core';
import { isPlatformBrowser } from '@angular/common';
import { Session, SupabaseClient, createClient } from '@supabase/supabase-js';

import { environment } from '../../environments/environment';

/**
 * Cliente do Supabase Auth. Só é criado no navegador: no servidor (SSR)
 * não existe localStorage nem janela para o login com Google.
 */
@Injectable({ providedIn: 'root' })
export class SupabaseService {
  private readonly noNavegador = isPlatformBrowser(inject(PLATFORM_ID));
  private instancia: SupabaseClient | null = null;

  get configurado(): boolean {
    return !!environment.supabaseUrl && !!environment.supabaseAnonKey;
  }

  private get cliente(): SupabaseClient | null {
    if (!this.noNavegador || !this.configurado) {
      return null;
    }

    this.instancia ??= createClient(environment.supabaseUrl, environment.supabaseAnonKey, {
      auth: {
        flowType: 'pkce',
        persistSession: true,
        autoRefreshToken: true,
        detectSessionInUrl: true,
      },
    });

    return this.instancia;
  }

  /** Sessão atual (também conclui o retorno do Google, se houver ?code= na URL). */
  async sessao(): Promise<Session | null> {
    const cliente = this.cliente;

    if (!cliente) {
      return null;
    }

    const { data } = await cliente.auth.getSession();
    return data.session;
  }

  async token(): Promise<string | null> {
    return (await this.sessao())?.access_token ?? null;
  }

  async entrarComGoogle(): Promise<void> {
    const cliente = this.cliente;

    if (!cliente) {
      throw new Error('Supabase não configurado em src/environments/environment.ts.');
    }

    const { error } = await cliente.auth.signInWithOAuth({
      provider: 'google',
      options: {
        redirectTo: `${window.location.origin}/login`,
        queryParams: {
          // Sugere ao Google contas do domínio institucional.
          // A validação de verdade é feita no backend.
          hd: environment.dominioInstitucional,
          prompt: 'select_account',
        },
      },
    });

    if (error) {
      throw error;
    }
  }

  async sair(): Promise<void> {
    await this.cliente?.auth.signOut();
  }
}
