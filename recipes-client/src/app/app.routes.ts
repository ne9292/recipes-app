import { Routes } from '@angular/router';
import { authGuard } from './guards/auth.guard';
import { adminGuard } from './guards/admin.guard';
import { uploaderGuard } from './guards/uploader.guard';

export const routes: Routes = [
  { path: '', redirectTo: 'home', pathMatch: 'full' },

  // ─── פתוח לכולם ───
  {
    path: 'home',
    title: 'FLAVOR · ספר מתכונים משפחתי',
    loadComponent: () => import('./components/home/home.component').then(m => m.HomeComponent),
  },
  {
    path: 'categories',
    title: 'קטגוריות · FLAVOR',
    loadComponent: () => import('./components/categories/categories.component').then(m => m.CategoriesComponent),
  },
  {
    path: 'recipes',
    title: 'מתכונים · FLAVOR',
    loadComponent: () => import('./components/recipe-list/recipe-list.component').then(m => m.RecipeListComponent),
  },
  {
    path: 'login',
    title: 'התחברות · FLAVOR',
    loadComponent: () => import('./components/auth/auth.component').then(m => m.AuthComponent),
  },
  {
    path: 'register',
    title: 'הרשמה · FLAVOR',
    loadComponent: () => import('./components/auth/auth.component').then(m => m.AuthComponent),
  },

  // ─── משתמש מחובר ───
  {
    path: 'favorites',
    title: 'המועדפים שלי · FLAVOR',
    loadComponent: () => import('./components/favorites/favorites.component').then(m => m.FavoritesComponent),
    canActivate: [authGuard],
  },

  // ─── מורשי העלאה (חייבים לבוא לפני recipes/:id) ───
  {
    path: 'recipes/add',
    title: 'שיתוף מתכון · FLAVOR',
    loadComponent: () => import('./components/add-recipe/add-recipe.component').then(m => m.AddRecipeComponent),
    canActivate: [uploaderGuard],
  },
  {
    path: 'recipes/edit/:id',
    title: 'עריכת מתכון · FLAVOR',
    loadComponent: () => import('./components/add-recipe/add-recipe.component').then(m => m.AddRecipeComponent),
    canActivate: [uploaderGuard],
  },
  {
    path: 'recipes/:id',
    title: 'מתכון · FLAVOR',
    loadComponent: () => import('./components/recipe-detail/recipe-detail.component').then(m => m.RecipeDetailComponent),
  },

  // ─── מנהל ───
  {
    path: 'admin',
    title: 'ניהול · FLAVOR',
    loadComponent: () => import('./components/admin/admin.component').then(m => m.AdminComponent),
    canActivate: [adminGuard],
  },
  {
    path: 'addCategory',
    title: 'קטגוריה חדשה · FLAVOR',
    loadComponent: () => import('./components/addCategory/addCategory.component').then(m => m.AddCategory),
    canActivate: [adminGuard],
  },
  {
    path: 'addCategory/:id',
    title: 'עריכת קטגוריה · FLAVOR',
    loadComponent: () => import('./components/addCategory/addCategory.component').then(m => m.AddCategory),
    canActivate: [adminGuard],
  },

  {
    path: '**',
    title: 'הדף לא נמצא · FLAVOR',
    loadComponent: () => import('./components/not-found/not-found.component').then(m => m.NotFoundComponent),
  },
];
