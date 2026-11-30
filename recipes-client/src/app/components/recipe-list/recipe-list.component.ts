import { Component, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { RecipeService, RecipeSort } from '../../services/recipe.service';
import { CategoryService } from '../../services/category.service';
import { AuthService } from '../../services/auth.service';
import { Recipe, KOSHER_TYPES, KosherType, kosherLabel } from '../../models/recipe.model';
import { mediaUrl, useFallbackImage } from '../../shared/media';

@Component({
  selector: 'app-recipe-list',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './recipe-list.component.html',
  styleUrl: './recipe-list.component.css'
})
export class RecipeListComponent implements OnInit {
  readonly mediaUrl = mediaUrl;
  readonly onImageError = useFallbackImage;
  readonly kosherTypes = KOSHER_TYPES;
  readonly kosherLabel = kosherLabel;

  recipes = signal<Recipe[]>([]);
  loading = signal(false);
  categoryId = signal<number | null>(null);
  categoryName = signal('');
  promotionMessage = signal('');
  promotionError = signal('');

  searchIngredients = '';
  sortBy: RecipeSort = '';
  kosherFilter = signal<KosherType | null>(null);

  constructor(
    private recipeService: RecipeService,
    private categoryService: CategoryService,
    public authService: AuthService,
    private router: Router,
    private route: ActivatedRoute
  ) {}

  ngOnInit(): void {
    this.route.queryParamMap.subscribe(params => {
      const id = Number(params.get('category_id')) || null;
      this.categoryId.set(id);
      this.categoryName.set('');
      if (id) {
        this.categoryService.getCategoryById(id).subscribe({
          next: (cat) => this.categoryName.set(cat.name),
          error: () => this.categoryName.set('')
        });
      }
      this.loadRecipes();
    });
  }

  loadRecipes(): void {
    const ingredients = this.searchIngredients.split(',').map(i => i.trim()).filter(Boolean);
    this.loading.set(true);
    this.recipeService.getRecipes({ sort: this.sortBy, categoryId: this.categoryId(), type: this.kosherFilter(), ingredients }).subscribe({
      next: (data) => { this.recipes.set(data); this.loading.set(false); },
      error: () => { this.recipes.set([]); this.loading.set(false); }
    });
  }

  setKosherFilter(type: KosherType | null): void {
    this.kosherFilter.set(this.kosherFilter() === type ? null : type);
    this.loadRecipes();
  }

  /** "העלאת מתכון לקטגוריה הזו" - הקטגוריה תינעל בטופס */
  addToCategory(): void {
    this.router.navigate(['/recipes/add'], { queryParams: { category_id: this.categoryId() } });
  }

  resetFilters(): void {
    this.searchIngredients = '';
    this.kosherFilter.set(null);
    if (this.categoryId()) this.clearCategory();
    else this.loadRecipes();
  }

  clearSearch(): void {
    this.searchIngredients = '';
    this.loadRecipes();
  }

  clearCategory(): void {
    this.router.navigate(['/recipes']);
  }

  openRecipe(id: number): void {
    this.router.navigate(['/recipes', id]);
  }

  deleteRecipe(recipe: Recipe, event: Event): void {
    event.stopPropagation();
    if (!confirm(`למחוק את המתכון "${recipe.title}"?`)) return;
    this.recipeService.deleteRecipe(recipe.id).subscribe({
      next: () => this.recipes.update(list => list.filter(r => r.id !== recipe.id)),
      error: (err) => alert(err.error?.error || 'שגיאה במחיקה')
    });
  }

  canDelete(recipe: Recipe): boolean {
    return this.authService.isAdmin() || this.authService.getUserId() === recipe.user_id;
  }

  requestPromotion(): void {
    this.promotionMessage.set('');
    this.promotionError.set('');
    this.authService.requestPromotion().subscribe({
      next: (res: any) => this.promotionMessage.set(res.message),
      error: (err) => this.promotionError.set(err.error?.error || 'שגיאה בשליחת הבקשה')
    });
  }
}
