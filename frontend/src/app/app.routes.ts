import { Routes } from '@angular/router';
import { Login } from './pages/login/login';
import { Home } from './pages/home/home';
import { Chat } from './pages/chat/chat';
import { Historico } from './pages/historico/historico';
import { Cadastro } from './pages/cadastro/cadastro';
import { alunoGuard, cadastroGuard } from './core/auth.guard';

export const routes: Routes = [
  {
    path: 'login',
    component: Login
  },
  {
    path: 'cadastro',
    component: Cadastro,
    canActivate: [cadastroGuard]
  },
  {
    path: 'home',
    component: Home,
    canActivate: [alunoGuard]
  },
  {
    path: 'chat',
    component: Chat,
    canActivate: [alunoGuard]
  },
  {
    path: 'chat/:id',
    component: Chat,
    canActivate: [alunoGuard]
  },
  {
    path: 'historico',
    component: Historico,
    canActivate: [alunoGuard]
  },
  {
    path: '',
    redirectTo: 'home',
    pathMatch: 'full'
  },
  {
    path: '**',
    redirectTo: 'home'
  }
];
