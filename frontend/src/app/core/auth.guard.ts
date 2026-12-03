import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';

import { SessaoService } from './sessao.service';

/** Rotas do aluno: exige login Google válido e RA cadastrado. */
export const alunoGuard: CanActivateFn = async () => {
  // inject() só funciona antes do primeiro await
  const router = inject(Router);
  const destino = await inject(SessaoService).destino();

  if (destino === 'cadastro') {
    return router.parseUrl('/cadastro');
  }

  return destino ?? true;
};

/** Tela de cadastro: exige login, mas só enquanto o RA não foi informado. */
export const cadastroGuard: CanActivateFn = async () => {
  const router = inject(Router);
  const destino = await inject(SessaoService).destino();

  if (destino === 'cadastro') {
    return true;
  }

  return destino ?? router.parseUrl('/home');
};
