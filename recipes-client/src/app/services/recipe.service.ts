import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { Recipe } from '../models/recipe.model';

@Injectable({ providedIn: 'root' })
export class RecipeService {
  private readonly base = `${environment.apiUrl}/recipes`;

  constructor(private http: HttpClient) {}

  getRecipes(sortBy?: string): Observable<Recipe[]> {
    let params = new HttpParams();
    if (sortBy) params = params.set('sort', sortBy);
    return this.http.get<Recipe[]>(this.base, { params });
  }

  searchByIngredients(ingredients: string[]): Observable<Recipe[]> {
    const params = new HttpParams().set('ingredients', ingredients.join(','));
    return this.http.get<Recipe[]>(this.base, { params });
  }

  addRecipe(formData: FormData): Observable<any> {
    return this.http.post(`${this.base}/add`, formData);
  }

  deleteRecipe(id: number): Observable<any> {
    const params = new HttpParams().set('id', id.toString());
    return this.http.delete(`${this.base}/delete`, { params });
  }
}
