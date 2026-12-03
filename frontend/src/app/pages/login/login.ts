import { Component, OnInit, inject, signal } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';

import { SessaoService } from '../../core/sessao.service';
import { SupabaseService } from '../../core/supabase.service';

const MENSAGENS_ERRO: Record<string, string> = {
  dominio: 'Acesso permitido apenas com e-mail institucional @eniac.edu.br.',
  sessao: 'Sua sessão expirou. Entre novamente.',
  api: 'Não foi possível conectar ao servidor do MentorIA. Verifique se a API está rodando.',
};

@Component({
  imports: [],
  selector: 'app-login',
  styleUrl: './login.css',
  templateUrl: './login.html',
})
export class Login implements OnInit {
  private readonly supabase = inject(SupabaseService);
  private readonly sessao = inject(SessaoService);
  private readonly router = inject(Router);
  private readonly rota = inject(ActivatedRoute);

  readonly carregando = signal(true);
  readonly erro = signal<string | null>(null);
  readonly configurado = this.supabase.configurado;

  async ngOnInit(): Promise<void> {
    const codigoErro = this.rota.snapshot.queryParamMap.get('erro');

    if (codigoErro) {
      this.erro.set(MENSAGENS_ERRO[codigoErro] ?? MENSAGENS_ERRO['api']);
    }

    // Ao voltar do Google, o Supabase conclui o login aqui
    // e o aluno segue para o cadastro ou para a home.
    try {
      if (!codigoErro && (await this.supabase.sessao())) {
        const destino = await this.sessao.destino();

        if (destino === 'cadastro') {
          await this.router.navigate(['/cadastro'], { replaceUrl: true });
          return;
        }

        await this.router.navigateByUrl(destino ?? '/home', { replaceUrl: true });
        return;
      }
    } catch {
      this.erro.set('Não foi possível concluir o login. Tente novamente.');
    }

    this.carregando.set(false);
  }

  async entrar(): Promise<void> {
    this.erro.set(null);
    this.carregando.set(true);

    try {
      // Redireciona para o Google; a página só volta após o login
      await this.supabase.entrarComGoogle();
    } catch (erro) {
      this.erro.set(erro instanceof Error ? erro.message : 'Não foi possível iniciar o login.');
      this.carregando.set(false);
    }
  }
}
