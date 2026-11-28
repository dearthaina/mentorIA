
import { Component } from '@angular/core';

@Component({
  selector: 'app-chat',
  imports: [],
  templateUrl: './chat.html',
  styleUrl: './chat.css',
})
export class Chat {

  selectedFiles: File[] = [];

  formatFileSize(size: number): string {
  return (size / (1024 * 1024)).toFixed(2) + ' MB';
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;

    if (input.files && input.files.length > 0) {
      const files = Array.from(input.files);

      const MAX_SIZE = 500 * 1024 * 1024;

      const pdfFiles = files.filter(file =>
        file.type === 'application/pdf' ||
        file.name.toLowerCase().endsWith('.pdf')
      );

      const invalidFiles = files.length - pdfFiles.length;

      const validFiles = pdfFiles.filter(file => file.size <= MAX_SIZE);

      const oversizedFiles = pdfFiles.length - validFiles.length;

      if (invalidFiles > 0) {
        alert('Apenas arquivos PDF são permitidos.');
      }

      if (oversizedFiles > 0) {
        alert('Cada arquivo PDF pode ter no máximo 500 MB.');
      }

      this.selectedFiles = [...this.selectedFiles, ...validFiles];

      input.value = '';
    }
  }

  removeFile(index: number): void {
    this.selectedFiles.splice(index, 1);
  }

}
