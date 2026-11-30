import { Component, OnInit, signal } from '@angular/core';
import { FormBuilder, FormGroup, Validators, ReactiveFormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { CategoryService } from '../../services/category.service';
import { mediaUrl, useFallbackImage } from '../../shared/media';

@Component({
  selector: 'app-add-category',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './addCategory.component.html',
  styleUrl: './addCategory.component.css'
})
export class AddCategory implements OnInit {
  readonly mediaUrl = mediaUrl;
  readonly onImageError = useFallbackImage;

  categoryForm: FormGroup;
  selectedFile: File | null = null;
  categoryId: number | null = null;

  imagePreview = signal<string | null>(null);
  loading = signal(false);
  message = signal('');
  isError = signal(false);
  isEditMode = signal(false);

  constructor(
    private fb: FormBuilder,
    private categoryService: CategoryService,
    private route: ActivatedRoute,
    private router: Router
  ) {
    this.categoryForm = this.fb.group({
      name: ['', Validators.required],
      description: ['']
    });
  }

  ngOnInit(): void {
    this.route.paramMap.subscribe(params => {
      const id = Number(params.get('id'));
      if (id) {
        this.isEditMode.set(true);
        this.categoryId = id;
        this.loadCategory(id);
      }
    });
  }

  private loadCategory(id: number): void {
    this.categoryService.getCategoryById(id).subscribe({
      next: (data) => {
        this.categoryForm.patchValue({ name: data.name, description: data.description });
        this.imagePreview.set(mediaUrl(data.photo));
      },
      error: () => this.showFeedback('שגיאה בטעינת נתוני הקטגוריה', true)
    });
  }

  onFileSelected(event: Event): void {
    const file = (event.target as HTMLInputElement).files?.[0];
    if (!file) return;
    this.selectedFile = file;
    const reader = new FileReader();
    reader.onload = () => this.imagePreview.set(reader.result as string);
    reader.readAsDataURL(file);
  }

  onSubmit(): void {
    if (this.categoryForm.invalid) {
      this.showFeedback('נא להזין שם קטגוריה', true);
      return;
    }
    if (!this.isEditMode() && !this.selectedFile) {
      this.showFeedback('נא לבחור תמונה לקטגוריה', true);
      return;
    }

    const formData = new FormData();
    formData.append('name', this.categoryForm.value.name.trim());
    formData.append('description', this.categoryForm.value.description ?? '');
    if (this.selectedFile) formData.append('photo', this.selectedFile);

    const request = this.isEditMode()
      ? this.categoryService.editCategory(this.categoryId!, formData)
      : this.categoryService.addCategory(formData);

    this.loading.set(true);
    this.message.set('');
    request.subscribe({
      next: () => {
        this.showFeedback(this.isEditMode() ? 'הקטגוריה עודכנה!' : 'הקטגוריה נוספה!', false);
        setTimeout(() => this.router.navigate(['/admin'], { queryParams: { tab: 'categories' } }), 1000);
      },
      error: (err) => {
        this.loading.set(false);
        this.showFeedback(err.error?.error || 'שגיאה בשמירה', true);
      }
    });
  }

  private showFeedback(msg: string, isErr: boolean): void {
    this.message.set(msg);
    this.isError.set(isErr);
  }
}
