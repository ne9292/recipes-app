import { Injectable } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { Observable } from "rxjs";
import { environment } from "../../environments/environment";

@Injectable({
  providedIn: 'root'
})
export class CategoryService {
  private apiUrl = `${environment.apiUrl}/categories`;

  constructor(private http: HttpClient) {}

  // שליפת כל הקטגוריות
  getCategories(): Observable<any[]> {
    return this.http.get<any[]>(this.apiUrl);
  }

  // שליפת קטגוריה בודדת (לעמוד עריכה - למלא את הטופס בנתונים קיימים)
  getCategoryById(id: number): Observable<any> {
    return this.http.get<any>(`${this.apiUrl}/${id}`);
  }

  // הוספת קטגוריה חדשה (מנהל בלבד)
  addCategory(formData: FormData): Observable<any> {
    return this.http.post<any>(this.apiUrl, formData);
  }

  // עריכת קטגוריה קיימת (מנהל בלבד)
  editCategory(id: number, formData: FormData): Observable<any> {
    return this.http.put<any>(`${this.apiUrl}/${id}`, formData);
  }

  // מחיקת קטגוריה (מנהל בלבד) - תיכשל אם יש מתכונים בקטגוריה (400)
  deleteCategory(id: number): Observable<any> {
    return this.http.delete<any>(`${this.apiUrl}/${id}`);
  }
}