import { Component, output } from '@angular/core';

@Component({
  selector: 'app-historico-vazio',
  standalone: true,
  imports: [],
  templateUrl: './historico-vazio.html',
  styleUrl: './historico-vazio.css',
})
export class HistoricoVazio {
  novaConversa = output<void>();
}