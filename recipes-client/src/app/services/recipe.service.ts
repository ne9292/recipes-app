import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { KosherType, Recipe } from '../models/recipe.model';

export type RecipeSort = '' | 'time' | 'likes' | 'views';

export interface RecipeQuery {
  sort?: RecipeSort;
  categoryId?: number | null;
  type?: KosherType | '' | null;
  ingredients?: string[];
}

@Injectable({ providedIn: 'root' })
export class RecipeService {
  private readonly base = `${environment.apiUrl}/recipes`;

  constructor(private http: HttpClient) {}

  /** רשימת מתכונים. הסינון והמיון מתבצעים בשרת */
  getRecipes(query: RecipeQuery | RecipeSort = {}): Observable<Recipe[]> {
    const q: RecipeQuery = typeof query === 'string' ? { sort: query } : query;
    let params = new HttpParams();
    if (q.sort) params = params.set('sort', q.sort);
    if (q.categoryId) params = params.set('category_id', q.categoryId);
    if (q.type) params = params.set('type', q.type);
    if (q.ingredients?.length) params = params.set('ingredients', q.ingredients.join(','));
    return this.http.get<Recipe[]>(this.base, { params });
  }

  /** countView=false - טעינה בלי להעלות את מונה הצפיות (למשל במסך עריכה) */
  getRecipeById(id: number, countView = true): Observable<Recipe> {
    const params = countView ? undefined : new HttpParams().set('view', '0');
    return this.http.get<Recipe>(`${this.base}/${id}`, { params });
  }

  /** המתכונים שהמשתמש המחובר שמר למועדפים */
  getFavorites(): Observable<Recipe[]> {
    return this.http.get<Recipe[]>(`${this.base}/favorites`);
  }

  /** הוספת מתכון (FormData: image_file + recipe_data כ-JSON) */
  addRecipe(formData: FormData): Observable<{ recipe: Recipe }> {
    return this.http.post<{ recipe: Recipe }>(`${this.base}/add`, formData);
  }

  /** עריכת מתכון (FormData: recipe_data כ-JSON + image_file אופציונלי) */
  updateRecipe(id: number, formData: FormData): Observable<{ recipe: Recipe }> {
    return this.http.put<{ recipe: Recipe }>(`${this.base}/edit/${id}`, formData);
  }

  deleteRecipe(id: number): Observable<any> {
    return this.http.delete(`${this.base}/delete/${id}`);
  }
}
