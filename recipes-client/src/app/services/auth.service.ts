import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { Observable, tap } from 'rxjs';
import { environment } from '../../environments/environment';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly TOKEN_KEY = 'auth_token';
  private readonly ROLE_KEY = 'user_role';
  private readonly base = `${environment.apiUrl}/user`;

  constructor(private http: HttpClient, private router: Router) {}

  login(email: string, password: string): Observable<any> {
    return this.http.post(`${this.base}/login`, { email, password }).pipe(
      tap((res: any) => {
        localStorage.setItem(this.TOKEN_KEY, res.token);
        localStorage.setItem(this.ROLE_KEY, res.role);
      })
    );
  }

  register(email: string, password: string): Observable<any> {
    return this.http.post(`${this.base}/register`, { email, password });
  }

  logout(): void {
    localStorage.removeItem(this.TOKEN_KEY);
    localStorage.removeItem(this.ROLE_KEY);
    this.router.navigate(['/login']);
  }

  getToken(): string | null {
    return localStorage.getItem(this.TOKEN_KEY);
  }

  getRole(): string | null {
    return localStorage.getItem(this.ROLE_KEY);
  }

  isLoggedIn(): boolean {
    return !!this.getToken();
  }

  isAdmin(): boolean {
    return this.getRole()?.toLowerCase() === 'admin';
  }

  isUploader(): boolean {
    const role = this.getRole()?.toLowerCase();
    return role === 'uploader' || role === 'admin';
  }

  isReader(): boolean {
    return !this.isUploader();
  }

  requestPromotion(): Observable<any> {
    return this.http.post(`${this.base}/request_for_promotion`, {});
  }

  getAllUsers(): Observable<any[]> {
    return this.http.get<any[]>(`${this.base}/all_users`);
  }

  approveUploader(userId: number): Observable<any> {
    return this.http.post(`${this.base}/approve_uploader`, { user_id: userId });
  }
}
