import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-not-found',
  standalone: true,
  imports: [RouterLink],
  template: `
    <main class="container">
      <div class="state not-found">
        <p class="not-found__code">404</p>
        <h1 class="page-title">הדף לא נמצא</h1>
        <p class="page-subtitle">אולי המתכון נמחק, או שהכתובת לא נכונה</p>
        <div class="not-found__actions">
          <a class="btn btn-primary" routerLink="/home">לעמוד הבית</a>
          <a class="btn btn-outline" routerLink="/recipes">לכל המתכונים</a>
        </div>
      </div>
    </main>
  `,
  styles: [`
    .not-found { padding: 96px 24px; }
    .not-found__code {
      font-family: 'Raleway', sans-serif;
      font-size: 96px;
      font-weight: 300;
      letter-spacing: .1em;
      color: var(--c-line-strong);
      line-height: 1;
      margin-bottom: 16px;
    }
    .not-found__actions { display: flex; justify-content: center; gap: 12px; margin-top: 24px; }
  `]
})
export class NotFoundComponent {}
