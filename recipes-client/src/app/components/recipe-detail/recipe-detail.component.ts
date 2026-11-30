import { Component, OnInit, signal, computed } from '@angular/core';
import { DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { RecipeService } from '../../services/recipe.service';
import { InteractionService, RecipeComment } from '../../services/interaction.service';
import { AuthService } from '../../services/auth.service';
import { Recipe, kosherLabel } from '../../models/recipe.model';
import { mediaUrl, useFallbackImage } from '../../shared/media';

interface CommentNode extends RecipeComment {
  replies: CommentNode[];
}

@Component({
  selector: 'app-recipe-detail',
  standalone: true,
  imports: [FormsModule, DatePipe, RouterLink],
  templateUrl: './recipe-detail.component.html',
  styleUrl: './recipe-detail.component.css'
})
export class RecipeDetailComponent implements OnInit {
  readonly mediaUrl = mediaUrl;
  readonly onImageError = useFallbackImage;
  readonly kosherLabel = kosherLabel;

  recipe = signal<Recipe | null>(null);
  loading = signal(true);
  notFound = signal(false);
  selectedImageIndex = signal(0);
  comments = signal<CommentNode[]>([]);
  replyingTo = signal<number | null>(null);
  commentError = signal('');

  newCommentText = '';
  replyText = '';

  readonly images = computed(() => this.recipe()?.all_image_paths?.filter(Boolean) ?? []);
  readonly currentImage = computed(() => this.images()[this.selectedImageIndex()] ?? this.recipe()?.image_path);

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private recipeService: RecipeService,
    private interactionService: InteractionService,
    public authService: AuthService
  ) {}

  ngOnInit(): void {
    this.route.paramMap.subscribe(params => {
      const id = Number(params.get('id'));
      if (id) {
        this.loadRecipe(id);
        this.loadComments(id);
      }
    });
  }

  loadRecipe(id: number): void {
    this.loading.set(true);
    this.notFound.set(false);
    this.recipeService.getRecipeById(id).subscribe({
      next: (data) => {
        this.recipe.set(data);
        this.selectedImageIndex.set(0);
        this.loading.set(false);
      },
      error: () => {
        this.notFound.set(true);
        this.loading.set(false);
      }
    });
  }

  loadComments(id: number): void {
    this.interactionService.getComments(id).subscribe({
      next: (data) => this.comments.set(this.buildCommentTree(data))
    });
  }

  private buildCommentTree(flat: RecipeComment[]): CommentNode[] {
    const map = new Map<number, CommentNode>();
    flat.forEach(c => map.set(c.id, { ...c, replies: [] }));
    const roots: CommentNode[] = [];
    map.forEach(node => {
      if (node.parent_id && map.has(node.parent_id)) {
        map.get(node.parent_id)!.replies.push(node);
      } else {
        roots.push(node);
      }
    });
    return roots;
  }

  selectImage(index: number): void {
    this.selectedImageIndex.set(index);
  }

  // ─── לייק / מועדפים ───
  toggleLike(): void {
    const recipe = this.recipe();
    if (!recipe || !this.requireLogin()) return;
    this.interactionService.toggleLike(recipe.id).subscribe({
      next: (res: any) => this.recipe.update(r => r && ({ ...r, is_liked: res.status === 'liked', likes_count: res.likes_count }))
    });
  }

  toggleFavorite(): void {
    const recipe = this.recipe();
    if (!recipe || !this.requireLogin()) return;
    this.interactionService.toggleFavorite(recipe.id).subscribe({
      next: (res: any) => this.recipe.update(r => r && ({ ...r, is_favorited: res.status === 'saved' }))
    });
  }

  // ─── תגובות ───
  addComment(): void {
    const recipe = this.recipe();
    const text = this.newCommentText.trim();
    if (!recipe || !text) return;
    this.commentError.set('');
    this.interactionService.postComment(recipe.id, text).subscribe({
      next: () => {
        this.newCommentText = '';
        this.loadComments(recipe.id);
      },
      error: (err) => this.commentError.set(err.error?.error || 'שגיאה בשליחת התגובה')
    });
  }

  startReply(commentId: number): void {
    this.replyingTo.set(commentId);
    this.replyText = '';
  }

  cancelReply(): void {
    this.replyingTo.set(null);
    this.replyText = '';
  }

  submitReply(): void {
    const recipe = this.recipe();
    const parentId = this.replyingTo();
    const text = this.replyText.trim();
    if (!recipe || !text || parentId === null) return;
    this.interactionService.postComment(recipe.id, text, parentId).subscribe({
      next: () => {
        this.cancelReply();
        this.loadComments(recipe.id);
      },
      error: (err) => this.commentError.set(err.error?.error || 'רק בעל המתכון יכול להשיב לתגובות')
    });
  }

  deleteComment(commentId: number): void {
    const recipe = this.recipe();
    if (!recipe || !confirm('למחוק את התגובה?')) return;
    this.interactionService.deleteComment(commentId).subscribe({
      next: () => this.loadComments(recipe.id),
      error: (err) => this.commentError.set(err.error?.error || 'שגיאה במחיקת התגובה')
    });
  }

  deleteRecipe(): void {
    const recipe = this.recipe();
    if (!recipe || !confirm(`למחוק את המתכון "${recipe.title}"?`)) return;
    this.recipeService.deleteRecipe(recipe.id).subscribe({
      next: () => this.router.navigate(['/recipes']),
      error: (err) => alert(err.error?.error || 'שגיאה במחיקה')
    });
  }

  // ─── הרשאות (תואמות לבדיקות בשרת) ───
  isRecipeOwner(): boolean {
    const recipe = this.recipe();
    return !!recipe && this.authService.getUserId() === recipe.user_id;
  }

  /** עריכה ומחיקה: מנהל או בעל המתכון */
  canEditRecipe(): boolean {
    return this.canDeleteRecipe();
  }

  canDeleteRecipe(): boolean {
    return this.authService.isAdmin() || this.isRecipeOwner();
  }

  canDeleteComment(comment: RecipeComment): boolean {
    if (!this.authService.isLoggedIn()) return false;
    return this.authService.isAdmin()
      || this.isRecipeOwner()
      || this.authService.getUserId() === comment.user_id;
  }

  private requireLogin(): boolean {
    if (this.authService.isLoggedIn()) return true;
    this.router.navigate(['/login']);
    return false;
  }
}
