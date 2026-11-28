
import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { HistoricoVazio } from '../../components/historico-vazio/historico-vazio';

@Component({
  selector: 'app-historico',
  standalone: true,
  imports: [HistoricoVazio],
  templateUrl: './historico.html',
  styleUrl: './historico.css',
})
export class Historico {
  semConversas = true;

  constructor(private router: Router) {}

  iniciarNovaConversa() {
    this.router.navigate(['/chat']);
  }
}
