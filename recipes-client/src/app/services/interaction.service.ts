import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

// 🟢 חדש - export כדי שרכיבים אחרים יוכלו להשתמש בטיפוס
export interface RecipeComment {
  id: number;
  user_id: number;
  author_name: string;
  text: string;
  date_posted: string;
  parent_id: number | null;
}

@Injectable({
  providedIn: 'root'
})
export class InteractionService {
  private apiUrl = `${environment.apiUrl}/interactions`;

  constructor(private http: HttpClient) {}

  toggleLike(recipeId: number): Observable<any> {
    return this.http.post<any>(`${this.apiUrl}/like/${recipeId}`, {});
  }

  toggleFavorite(recipeId: number): Observable<any> {
    return this.http.post<any>(`${this.apiUrl}/favorite/${recipeId}`, {});
  }

  getComments(recipeId: number): Observable<RecipeComment[]> {
    return this.http.get<RecipeComment[]>(`${this.apiUrl}/comments/${recipeId}`);
  }

  postComment(recipeId: number, text: string, parentId?: number): Observable<any> {
    const body: any = { text: text };
    if (parentId) {
      body.parent_id = parentId;
    }
    return this.http.post<any>(`${this.apiUrl}/comment/${recipeId}`, body);
  }

  // 🟢 חדש - היה חסר
  deleteComment(commentId: number): Observable<any> {
    return this.http.delete<any>(`${this.apiUrl}/comment/${commentId}`);
  }
}