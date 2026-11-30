import { HttpInterceptorFn, HttpErrorResponse } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';
import { AuthService } from '../services/auth.service';

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const authService = inject(AuthService);
  const router = inject(Router);
  const token = authService.getToken();

  if (token) {
    req = req.clone({ setHeaders: { Authorization: `Bearer ${token}` } });
  }

  return next(req).pipe(
    catchError((error: HttpErrorResponse) => {
      // אם השרת החזיר 401 - הטוקן פג תוקף או לא תקף
      if (error.status === 401) {
        authService.logout(); // מוחק את הטוקן והנתונים מה-localStorage
        router.navigate(['/login']); // מעביר לעמוד התחברות
      }
      return throwError(() => error);
    })
  );
};