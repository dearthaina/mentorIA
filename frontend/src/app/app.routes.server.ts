import { RenderMode, ServerRoute } from '@angular/ssr';

// O login (Supabase + Google) e os dados do aluno existem só no navegador,
// por isso todas as rotas são renderizadas no cliente (sem pré-renderização).
export const serverRoutes: ServerRoute[] = [
  {
    path: '**',
    renderMode: RenderMode.Client
  }
];
