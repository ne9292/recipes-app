import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-footer',
  standalone: true,
  imports: [RouterLink],
  template: `
    <footer class="site-footer">
      <nav class="site-footer__links">
        <a routerLink="/home">עמוד הבית</a>
        <a routerLink="/recipes">כל המתכונים</a>
        <a routerLink="/categories">קטגוריות</a>
      </nav>
      <p>© {{ year }} FLAVOR · ספר מתכונים משפחתי</p>
    </footer>
  `,
  styles: [`
    .site-footer {
      background: var(--c-footer);
      padding: 32px 24px;
      text-align: center;
      color: #bcaaa4;
      font-size: 13px;
    }
    .site-footer__links { display: flex; justify-content: center; gap: 24px; margin-bottom: 12px; }
    .site-footer__links a { color: #d7ccc8; font-size: 14px; }
    .site-footer__links a:hover { color: #fff; }
  `]
})
export class FooterComponent {
  readonly year = new Date().getFullYear();
}
