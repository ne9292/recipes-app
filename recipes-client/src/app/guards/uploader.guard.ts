import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

export const uploaderGuard = () => {
  const auth = inject(AuthService);
  if (auth.isLoggedIn() && auth.isUploader()) return true;

  if (auth.isLoggedIn()) return inject(Router).createUrlTree(['/home']);

  return inject(Router).createUrlTree(['/login']);
};