import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { RecipeService } from '../../services/recipe.service';
import { AuthService } from '../../services/auth.service';
import { Recipe } from '../../models/recipe.model';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-recipe-list',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './recipe-list.component.html',
  styleUrl: './recipe-list.component.css'
})
export class RecipeListComponent implements OnInit {
  recipes: Recipe[] = [];
  searchIngredients = '';
  sortBy = '';
  loading = false;
  apiUrl = environment.apiUrl;
  selectedRecipe: Recipe | null = null;
  selectedImageIndex = 0;
  promotionMessage = '';
  promotionError = '';

  constructor(
    private recipeService: RecipeService,
    public authService: AuthService,
    public router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadRecipes();
  }

  loadRecipes(): void {
    this.loading = true;
    this.recipeService.getRecipes(this.sortBy || undefined).subscribe({
      next: (data) => {
        this.recipes = data;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.recipes = [];
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  search(): void {
    const ingredients = this.searchIngredients.split(',').map(i => i.trim()).filter(Boolean);
    if (!ingredients.length) { this.loadRecipes(); return; }
    this.loading = true;
    this.recipeService.searchByIngredients(ingredients).subscribe({
      next: (data) => {
        this.recipes = data;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.recipes = [];
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  clearSearch(): void {
    this.searchIngredients = '';
    this.loadRecipes();
  }

  deleteRecipe(id: number): void {
    if (!confirm('למחוק את המתכון?')) return;
    this.recipeService.deleteRecipe(id).subscribe({
      next: () => {
        this.recipes = this.recipes.filter(r => r.id !== id);
        if (this.selectedRecipe?.id === id) this.selectedRecipe = null;
        this.cdr.detectChanges();
      },
      error: (err) => alert(err.error?.error || 'שגיאה במחיקה')
    });
  }

  openRecipe(recipe: Recipe): void {
    this.selectedRecipe = recipe;
    this.selectedImageIndex = 0;
  }

  closeRecipe(): void {
    this.selectedRecipe = null;
  }

  prevImage(): void {
    if (!this.selectedRecipe) return;
    const len = this.selectedRecipe.all_image_paths.length;
    this.selectedImageIndex = (this.selectedImageIndex - 1 + len) % len;
  }

  nextImage(): void {
    if (!this.selectedRecipe) return;
    const len = this.selectedRecipe.all_image_paths.length;
    this.selectedImageIndex = (this.selectedImageIndex + 1) % len;
  }

  requestPromotion(): void {
    this.promotionMessage = '';
    this.promotionError = '';
    this.authService.requestPromotion().subscribe({
      next: (res: any) => {
        this.promotionMessage = res.message;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.promotionError = err.error?.error || 'שגיאה בשליחת הבקשה';
        this.cdr.detectChanges();
      }
    });
  }

  goToAddRecipe(): void {
    this.router.navigate(['/recipes/add']);
  }

  logout(): void {
    this.authService.logout();
  }
}
