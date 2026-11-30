import { Component, HostListener, OnInit, signal, computed } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { RecipeService } from '../../services/recipe.service';
import { CategoryService } from '../../services/category.service';
import { AuthService } from '../../services/auth.service';
import { Ingredient, KOSHER_TYPES, KosherType } from '../../models/recipe.model';
import { mediaUrl } from '../../shared/media';

const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/gif', 'image/webp'];

/**
 * טופס מתכון - משמש גם להוספה (/recipes/add) וגם לעריכה (/recipes/edit/:id).
 * /recipes/add?category_id=5 => הקטגוריה נבחרת מראש וננעלת.
 */
@Component({
  selector: 'app-add-recipe',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './add-recipe.component.html',
  styleUrl: './add-recipe.component.css'
})
export class AddRecipeComponent implements OnInit {
  readonly kosherTypes = KOSHER_TYPES;

  // ─── מצב הטופס ───
  recipeId = signal<number | null>(null);
  readonly isEdit = computed(() => this.recipeId() !== null);

  title = '';
  instructions = '';
  prepTime: number | null = null;
  kosherType = signal<KosherType | null>(null);
  ingredients: Ingredient[] = [this.emptyIngredient()];
  imageFile: File | null = null;
  imagePreview = signal<string | null>(null);

  // ─── קטגוריות ───
  categories = signal<any[]>([]);
  selectedCategory = signal<any | null>(null);
  categoryLocked = signal(false);
  categorySearch = '';
  showDropdown = signal(false);
  private categorySearchTick = signal(0);
  readonly filteredCategories = computed(() => {
    this.categorySearchTick();
    const q = this.categorySearch.trim().toLowerCase();
    return this.categories().filter(c => c.name.toLowerCase().includes(q));
  });

  loading = signal(false);
  pageLoading = signal(false);
  error = signal('');

  private lockedCategoryId: number | null = null;

  constructor(
    private recipeService: RecipeService,
    private categoryService: CategoryService,
    private authService: AuthService,
    private route: ActivatedRoute,
    private router: Router
  ) {}

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id')) || null;
    this.recipeId.set(id);
    this.lockedCategoryId = Number(this.route.snapshot.queryParamMap.get('category_id')) || null;

    this.categoryService.getCategories().subscribe({
      next: (data) => {
        this.categories.set([...data].sort((a, b) => a.name.localeCompare(b.name, 'he')));
        if (this.lockedCategoryId && !id) {
          const cat = this.categories().find(c => c.id === this.lockedCategoryId);
          if (cat) {
            this.selectCategory(cat);
            this.categoryLocked.set(true);
          }
        }
      },
      error: () => this.error.set('שגיאה בטעינת הקטגוריות')
    });

    if (id) this.loadRecipe(id);
  }

  private loadRecipe(id: number): void {
    this.pageLoading.set(true);
    this.recipeService.getRecipeById(id, false).subscribe({
      next: (r) => {
        const canEdit = this.authService.isAdmin() || this.authService.getUserId() === r.user_id;
        if (!canEdit) {
          this.router.navigate(['/recipes', id]);
          return;
        }
        this.title = r.title;
        this.instructions = r.instructions;
        this.prepTime = r.prep_time ?? null;
        this.kosherType.set(r.type);
        this.ingredients = r.ingredients?.length
          ? r.ingredients.map(i => ({ ...i }))
          : [this.emptyIngredient()];
        this.imagePreview.set(mediaUrl(r.image_path));
        this.selectedCategory.set({ id: r.category_id, name: r.category_name });
        this.categorySearch = r.category_name ?? '';
        this.pageLoading.set(false);
      },
      error: () => {
        this.pageLoading.set(false);
        this.error.set('המתכון לא נמצא');
      }
    });
  }

  // ─── קטגוריה ───
  onCategoryInput(): void {
    this.showDropdown.set(true);
    this.categorySearchTick.update(n => n + 1);
    if (this.selectedCategory() && this.selectedCategory().name !== this.categorySearch) {
      this.selectedCategory.set(null);
    }
  }

  selectCategory(category: any): void {
    this.selectedCategory.set(category);
    this.categorySearch = category.name;
    this.showDropdown.set(false);
  }

  unlockCategory(): void {
    this.categoryLocked.set(false);
    this.categorySearch = '';
    this.selectedCategory.set(null);
    this.categorySearchTick.update(n => n + 1);
  }

  @HostListener('document:click', ['$event'])
  onDocumentClick(event: Event): void {
    if (!(event.target as HTMLElement).closest('.category-picker')) {
      this.showDropdown.set(false);
      if (!this.selectedCategory()) this.categorySearch = '';
    }
  }

  // ─── סוג ───
  setKosherType(type: KosherType): void {
    this.kosherType.set(this.kosherType() === type ? null : type);
  }

  // ─── רכיבים ───
  addIngredient(): void {
    this.ingredients.push(this.emptyIngredient());
  }

  removeIngredient(index: number): void {
    if (this.ingredients.length > 1) this.ingredients.splice(index, 1);
  }

  private emptyIngredient(): Ingredient {
    return { product: '', amount: null, unit: '' };
  }

  // ─── תמונה ───
  onFileChange(event: Event): void {
    const file = (event.target as HTMLInputElement).files?.[0];
    if (!file) return;
    if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
      this.error.set('קובץ לא תקין - יש לבחור תמונה (jpg, png, gif, webp)');
      return;
    }
    this.imageFile = file;
    this.error.set('');
    const reader = new FileReader();
    reader.onload = () => this.imagePreview.set(reader.result as string);
    reader.readAsDataURL(file);
  }

  // ─── שמירה ───
  submit(): void {
    const validationError = this.validate();
    if (validationError) {
      this.error.set(validationError);
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }

    const payload = {
      title: this.title.trim(),
      instructions: this.instructions.trim(),
      category_id: this.selectedCategory().id,
      prep_time: this.prepTime || 30,
      type: this.kosherType(),
      ingredients: this.ingredients.filter(i => i.product.trim()),
    };
    const formData = new FormData();
    formData.append('recipe_data', JSON.stringify(payload));
    if (this.imageFile) formData.append('image_file', this.imageFile);

    const id = this.recipeId();
    const request = id ? this.recipeService.updateRecipe(id, formData) : this.recipeService.addRecipe(formData);

    this.loading.set(true);
    this.error.set('');
    request.subscribe({
      next: (res) => this.router.navigate(['/recipes', res.recipe.id]),
      error: (err) => {
        this.loading.set(false);
        this.error.set(err.error?.error || 'שגיאה בשמירת המתכון');
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    });
  }

  private validate(): string {
    if (!this.title.trim()) return 'נא להזין שם למנה';
    if (!this.selectedCategory()) return 'נא לבחור קטגוריה מהרשימה';
    if (!this.instructions.trim()) return 'נא להזין את אופן ההכנה';
    if (!this.isEdit() && !this.imageFile) return 'נא לבחור תמונה';
    const missing = this.ingredients.find(i => i.product.trim() && (!i.amount || i.amount <= 0));
    if (missing) return `נא להזין כמות לרכיב "${missing.product}"`;
    return '';
  }

  cancel(): void {
    const id = this.recipeId();
    if (id) this.router.navigate(['/recipes', id]);
    else if (this.lockedCategoryId) this.router.navigate(['/recipes'], { queryParams: { category_id: this.lockedCategoryId } });
    else this.router.navigate(['/recipes']);
  }
}
