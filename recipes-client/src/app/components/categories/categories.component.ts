import { Component, Input, OnInit, signal } from '@angular/core';
import { Router } from '@angular/router';
import { CategoryService } from '../../services/category.service';
import { mediaUrl, useFallbackImage } from '../../shared/media';

@Component({
  selector: 'app-categories',
  standalone: true,
  templateUrl: './categories.component.html',
  styleUrl: './categories.component.css'
})
export class CategoriesComponent implements OnInit {
  /** במצב ניהול (בתוך פאנל המנהל) - בלי כותרת דף, עם כפתורי עריכה/מחיקה */
  @Input() adminMode = false;

  readonly mediaUrl = mediaUrl;
  readonly onImageError = useFallbackImage;

  categories = signal<any[]>([]);
  loading = signal(false);
  error = signal('');

  constructor(
    private router: Router,
    private categoryService: CategoryService
  ) {}

  ngOnInit(): void {
    this.loadCategories();
  }

  loadCategories(): void {
    this.loading.set(true);
    this.categoryService.getCategories().subscribe({
      next: (data) => {
        this.categories.set([...data].sort((a, b) => a.name.localeCompare(b.name, 'he')));
        this.loading.set(false);
      },
      error: () => {
        this.error.set('שגיאה בטעינת הקטגוריות');
        this.loading.set(false);
      }
    });
  }

  openCategory(id: number): void {
    this.router.navigate(['/recipes'], { queryParams: { category_id: id } });
  }

  editCategory(id: number, event: Event): void {
    event.stopPropagation();
    this.router.navigate(['/addCategory', id]);
  }

  deleteCategory(cat: any, event: Event): void {
    event.stopPropagation();
    if (!confirm(`למחוק את הקטגוריה "${cat.name}"?`)) return;
    this.error.set('');
    this.categoryService.deleteCategory(cat.id).subscribe({
      next: () => this.categories.update(list => list.filter(c => c.id !== cat.id)),
      error: (err) => this.error.set(err.error?.error || 'שגיאה במחיקת הקטגוריה')
    });
  }
}
