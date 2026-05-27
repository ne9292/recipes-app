import { Component, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { RecipeService } from '../../services/recipe.service';
import { Ingredient } from '../../models/recipe.model';

@Component({
  selector: 'app-add-recipe',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './add-recipe.component.html',
  styleUrl: './add-recipe.component.css'
})
export class AddRecipeComponent {
  title = '';
  type = 'Breakfast';
  instructions = '';
  prepTime: number | null = null;
  ingredients: Ingredient[] = [{ product: '', amount: 0, unit: '' }];
  imageFile: File | null = null;
  loading = false;
  error = '';

  readonly types = ['Breakfast', 'Lunch/Dinner', 'Dairy', 'Meat', 'Parve', 'Dessert', 'Snack'];

  constructor(
    private recipeService: RecipeService,
    private router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  addIngredient(): void {
    this.ingredients.push({ product: '', amount: 0, unit: '' });
  }

  removeIngredient(index: number): void {
    this.ingredients.splice(index, 1);
  }

  onFileChange(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (!input.files?.length) return;
    const file = input.files[0];
    const allowed = ['image/jpeg', 'image/png', 'image/gif', 'image/webp'];
    if (!allowed.includes(file.type)) {
      this.error = 'קובץ לא תקין — יש לבחור תמונה (jpg, png, gif, webp)';
      this.cdr.detectChanges();
      return;
    }
    this.imageFile = file;
    this.error = '';
  }

  submit(): void {
    if (!this.imageFile) { this.error = 'נא לבחור תמונה'; this.cdr.detectChanges(); return; }
    if (!this.title.trim()) { this.error = 'נא להזין כותרת'; this.cdr.detectChanges(); return; }
    if (!this.instructions.trim()) { this.error = 'נא להזין הוראות הכנה'; this.cdr.detectChanges(); return; }

    const validIngredients = this.ingredients.filter(i => i.product.trim());
    const formData = new FormData();
    formData.append('image_file', this.imageFile);
    formData.append('recipe_data', JSON.stringify({
      title: this.title.trim(),
      type: this.type,
      instructions: this.instructions.trim(),
      prep_time: this.prepTime ?? 30,
      ingredients: validIngredients
    }));

    this.loading = true;
    this.error = '';
    this.recipeService.addRecipe(formData).subscribe({
      next: () => this.router.navigate(['/recipes']),
      error: (err) => {
        this.error = err.error?.error || 'שגיאה בהוספת המתכון';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  cancel(): void {
    this.router.navigate(['/recipes']);
  }
}
