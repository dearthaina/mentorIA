import { Routes } from '@angular/router';
import { Login } from './pages/login/login';
import { Home } from './pages/home/home';
import { Chat } from './pages/chat/chat';
import { Historico } from './pages/historico/historico';
import { Cadastro } from './pages/cadastro/cadastro';

export const routes: Routes = [
  {
    path: 'login',
    component: Login
  },
  {
  path: 'cadastro',
  component: Cadastro
  },
  {
    path: 'home',
    component: Home
  },
  {
  path: 'chat',
  component: Chat
  },
  {
  path: 'historico',
  component: Historico
    },
  {
    path: '',
    redirectTo: 'login',
    pathMatch: 'full'
  }
];