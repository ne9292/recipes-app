import { Component, OnInit, AfterViewInit, ViewChild, ElementRef, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';
import { RecipeService } from '../../services/recipe.service';
import { CategoryService } from '../../services/category.service';
import { Recipe } from '../../models/recipe.model';
import { mediaUrl, useFallbackImage } from '../../shared/media';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './home.component.html',
  styleUrl: './home.component.css'
})
export class HomeComponent implements OnInit, AfterViewInit {
  @ViewChild('videoPlayer') videoPlayer?: ElementRef<HTMLVideoElement>;
  @ViewChild('categoriesTrack') categoriesTrack?: ElementRef<HTMLDivElement>;

  readonly mediaUrl = mediaUrl;
  readonly onImageError = useFallbackImage;

  topLikedRecipes = signal<Recipe[]>([]);
  categories = signal<any[]>([]);
  promotionMessage = signal('');
  promotionError = signal('');

  constructor(
    public authService: AuthService,
    private recipeService: RecipeService,
    private categoryService: CategoryService,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.categoryService.getCategories().subscribe({
      next: (data) => this.categories.set(data),
      error: (err) => console.error('Error loading categories', err)
    });

    this.recipeService.getRecipes('likes').subscribe({
      next: (data) => this.topLikedRecipes.set(data.slice(0, 4)),
      error: (err) => console.error('Error loading recipes', err)
    });
  }

  ngAfterViewInit(): void {
    const video = this.videoPlayer?.nativeElement;
    if (video) {
      video.muted = true;
      video.play().catch(() => { /* דפדפנים מסוימים חוסמים autoplay */ });
    }
  }

  openRecipe(id: number): void {
    this.router.navigate(['/recipes', id]);
  }

  openCategory(id: number): void {
    this.router.navigate(['/recipes'], { queryParams: { category_id: id } });
  }

  requestPromotion(): void {
    this.promotionMessage.set('');
    this.promotionError.set('');
    this.authService.requestPromotion().subscribe({
      next: (res: any) => this.promotionMessage.set(res.message),
      error: (err) => this.promotionError.set(err.error?.error || 'שגיאה בשליחת הבקשה')
    });
  }

  scrollCategories(direction: 'prev' | 'next'): void {
    // RTL: "הבא" = גלילה שמאלה
    const amount = 260;
    this.categoriesTrack?.nativeElement.scrollBy({ left: direction === 'next' ? -amount : amount, behavior: 'smooth' });
  }
}
