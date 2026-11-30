import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { LucideBot } from '@lucide/angular';

@Component({
  imports: [LucideBot, FormsModule],
  selector: 'app-ai-casting-page',
  styleUrl: './ai-casting-page.css',
  templateUrl: './ai-casting-page.html',
})
export class AiCastingPage {
  selectedImage: File | null = null;

  imagePreviewUrl: string | null = null;

  shortlistedActors: string[] = [];

  onImageSelected(event: Event) {
    const input = event.target as HTMLInputElement;

    if (input.files && input.files.length > 0) {
      const file = input.files[0];

      if (!file.type.startsWith('image/')) {
        return;
      }

      if (this.imagePreviewUrl) {
        URL.revokeObjectURL(this.imagePreviewUrl);
      }

      this.selectedImage = file;
      this.imagePreviewUrl = URL.createObjectURL(file);
    }
  }

  removeSelectedImage(input: HTMLInputElement) {
    if (this.imagePreviewUrl) {
      URL.revokeObjectURL(this.imagePreviewUrl);
    }

    this.selectedImage = null;
    this.imagePreviewUrl = null;
    input.value = '';
  }

  castingDescription = '';

  onCancel() {
    this.castingDescription = '';

    if (this.imagePreviewUrl) {
      URL.revokeObjectURL(this.imagePreviewUrl);
    }

    this.selectedImage = null;
    this.imagePreviewUrl = null;
  }

  onSubmit() {
    if (!this.castingDescription.trim()) {
      alert('Please enter a casting brief.');
      return;
    }

    console.log('Casting Brief:', this.castingDescription);
    console.log('Reference Image:', this.selectedImage);
  }

  actors = [
  {
    name: 'Kavindu Perera',
    role: 'Lead Actor',
    age: 32,
    match: 96,
    image: '/images/actrors/images.jpeg'
  },
  {
    name: 'Dinithi Fernando',
    role: 'Supporting Actor',
    age: 28,
    match: 91,
    image: '/images/actrors/image2.jpg'
  },
  {
    name: 'Ravindu Jayasuriya',
    role: 'Character Actor',
    age: 35,
    match: 87,
    image: '/images/actrors/image3.webp'
  }
];

addToShortlist(actorName: string) {
  if (!this.shortlistedActors.includes(actorName)) {
    this.shortlistedActors.push(actorName);
  }
}
}
