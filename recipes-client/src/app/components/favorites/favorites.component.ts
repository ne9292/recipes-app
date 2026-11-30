import { Component, OnInit, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { RecipeService } from '../../services/recipe.service';
import { InteractionService } from '../../services/interaction.service';
import { Recipe, kosherLabel } from '../../models/recipe.model';
import { mediaUrl, useFallbackImage } from '../../shared/media';

@Component({
  selector: 'app-favorites',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './favorites.component.html',
})
export class FavoritesComponent implements OnInit {
  readonly mediaUrl = mediaUrl;
  readonly onImageError = useFallbackImage;
  readonly kosherLabel = kosherLabel;

  recipes = signal<Recipe[]>([]);
  loading = signal(true);
  error = signal('');

  constructor(
    private recipeService: RecipeService,
    private interactionService: InteractionService,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.recipeService.getFavorites().subscribe({
      next: (data) => { this.recipes.set(data); this.loading.set(false); },
      error: () => { this.error.set('שגיאה בטעינת המועדפים'); this.loading.set(false); }
    });
  }

  openRecipe(id: number): void {
    this.router.navigate(['/recipes', id]);
  }

  removeFavorite(recipe: Recipe, event: Event): void {
    event.stopPropagation();
    this.interactionService.toggleFavorite(recipe.id).subscribe({
      next: () => this.recipes.update(list => list.filter(r => r.id !== recipe.id)),
      error: () => this.error.set('שגיאה בהסרה מהמועדפים')
    });
  }
}
