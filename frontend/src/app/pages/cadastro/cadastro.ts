
import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';

@Component({
  imports: [RouterLink, FormsModule],
  selector: 'app-cadastro',
  styleUrl: './cadastro.css',
  templateUrl: './cadastro.html',
})
export class Cadastro {

  nome = '';
  ra = '';
  email = '';
  senha = '';
  confirmarSenha = '';

  cadastrar() {

    if (!this.nome.trim()) {
      alert('Informe seu nome completo.');
      return;
    }

    if (!this.ra.trim()) {
      alert('Informe seu RA.');
      return;
    }

    if (!this.email.toLowerCase().endsWith('@eniac.edu.br')) {
      alert('Utilize um e-mail institucional @eniac.edu.br.');
      return;
    }

    if (this.senha.length < 8) {
      alert('A senha deve ter pelo menos 8 caracteres.');
      return;
    }

    if (this.senha !== this.confirmarSenha) {
      alert('As senhas não coincidem.');
      return;
    }

    console.log('Dados validados com sucesso!');
  }

}
