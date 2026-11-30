import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, map, of, shareReplay, catchError, tap } from 'rxjs';
import { environment } from '../../environments/environment';

interface LoginResponse {
  token: string;
  role: string;
  user_id: number;
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly TOKEN_KEY = 'auth_token';
  private readonly ROLE_KEY = 'user_role';
  private readonly USER_ID_KEY = 'user_id';
  private readonly base = `${environment.apiUrl}/user`;

  private googleClientId$?: Observable<string | null>;

  constructor(private http: HttpClient) {}

  login(email: string, password: string): Observable<LoginResponse> {
    return this.http.post<LoginResponse>(`${this.base}/login`, { email, password })
      .pipe(tap(res => this.saveSession(res)));
  }

  /** התחברות עם ה-ID token שהתקבל מ-Google */
  loginWithGoogle(credential: string): Observable<LoginResponse> {
    return this.http.post<LoginResponse>(`${this.base}/google`, { credential })
      .pipe(tap(res => this.saveSession(res)));
  }

  /** ה-Client ID של Google מוגדר בשרת (.env). null = התחברות Google לא מוגדרת */
  getGoogleClientId(): Observable<string | null> {
    this.googleClientId$ ??= this.http
      .get<{ google_client_id: string | null }>(`${this.base}/auth-config`)
      .pipe(map(c => c.google_client_id), catchError(() => of(null)), shareReplay(1));
    return this.googleClientId$;
  }

  register(username: string, email: string, password: string): Observable<any> {
    return this.http.post(`${this.base}/register`, { username, email, password });
  }

  /**
   * מרענן את התפקיד מול השרת (למשל אחרי שמנהל אישר את המשתמש כמעלה מתכונים),
   * כך שלא צריך להתנתק ולהתחבר מחדש. טוקן לא תקף יטופל ע"י ה-interceptor (401).
   */
  refreshProfile(): void {
    if (!this.isLoggedIn()) return;
    this.http.get<{ id: number; role: string }>(`${this.base}/me`).subscribe({
      next: (me) => {
        localStorage.setItem(this.ROLE_KEY, me.role);
        localStorage.setItem(this.USER_ID_KEY, String(me.id));
      },
      error: () => {}
    });
  }

  /** מוחק את פרטי ההתחברות. הניווט אחרי ההתנתקות באחריות מי שקרא לפונקציה */
  logout(): void {
    localStorage.removeItem(this.TOKEN_KEY);
    localStorage.removeItem(this.ROLE_KEY);
    localStorage.removeItem(this.USER_ID_KEY);
  }

  getToken(): string | null {
    return localStorage.getItem(this.TOKEN_KEY);
  }

  getRole(): string | null {
    return localStorage.getItem(this.ROLE_KEY);
  }

  getUserId(): number | null {
    const id = localStorage.getItem(this.USER_ID_KEY);
    return id ? Number(id) : null;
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

  /** משתמש מחובר שעדיין אין לו הרשאת העלאה */
  isReader(): boolean {
    return this.isLoggedIn() && !this.isUploader();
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

  private saveSession(res: LoginResponse): void {
    localStorage.setItem(this.TOKEN_KEY, res.token);
    localStorage.setItem(this.ROLE_KEY, res.role);
    localStorage.setItem(this.USER_ID_KEY, String(res.user_id));
  }
}
