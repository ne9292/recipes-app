import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

export const adminGuard = () => {
  const auth = inject(AuthService);
  if (auth.isLoggedIn() && auth.isAdmin()) return true;

  // אם מחובר אבל לא מנהל - נשלח לדף הבית (לא לlogin, כי הוא כן מחובר)
  if (auth.isLoggedIn()) return inject(Router).createUrlTree(['/home']);

  return inject(Router).createUrlTree(['/login']);
};