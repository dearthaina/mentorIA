import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { from, switchMap } from 'rxjs';

import { environment } from '../../environments/environment';
import { SupabaseService } from './supabase.service';

/** Anexa o access token do Supabase às requisições para a API do MentorIA. */
export const authInterceptor: HttpInterceptorFn = (requisicao, proximo) => {
  if (!requisicao.url.startsWith(environment.apiUrl)) {
    return proximo(requisicao);
  }

  const supabase = inject(SupabaseService);

  return from(supabase.token()).pipe(
    switchMap((token) =>
      proximo(
        token
          ? requisicao.clone({ setHeaders: { Authorization: `Bearer ${token}` } })
          : requisicao,
      ),
    ),
  );
};
