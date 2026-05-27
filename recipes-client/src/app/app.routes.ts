import { Routes } from '@angular/router';
import { authGuard } from './guards/auth.guard';

export const routes: Routes = [
  { path: '', redirectTo: 'recipes', pathMatch: 'full' },
  {
    path: 'login',
    loadComponent: () => import('./components/login/login.component').then(m => m.LoginComponent)
  },
  {
    path: 'register',
    loadComponent: () => import('./components/register/register.component').then(m => m.RegisterComponent)
  },
  {
    path: 'recipes',
    loadComponent: () => import('./components/recipe-list/recipe-list.component').then(m => m.RecipeListComponent),
    canActivate: [authGuard]
  },
  {
    path: 'recipes/add',
    loadComponent: () => import('./components/add-recipe/add-recipe.component').then(m => m.AddRecipeComponent),
    canActivate: [authGuard]
  },
  {
    path: 'admin',
    loadComponent: () => import('./components/admin/admin.component').then(m => m.AdminComponent),
    canActivate: [authGuard]
  },
  { path: '**', redirectTo: 'recipes' }
];
