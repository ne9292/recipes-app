import { Component, signal } from '@angular/core';
import { Router, RouterOutlet, NavigationEnd } from '@angular/router';
import { filter } from 'rxjs';
import { NavbarComponent } from './components/navbar/navbar';
import { FooterComponent } from './components/footer/footer.component';
import { AuthService } from './services/auth.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, NavbarComponent, FooterComponent],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  /** עמודים במסך מלא - בלי תפריט ופוטר */
  private readonly fullscreenRoutes = ['/login', '/register'];

  showChrome = signal(true);

  constructor(private router: Router, private authService: AuthService) {
    // מרענן תפקיד ו-user_id מהשרת בכל טעינה של האפליקציה
    this.authService.refreshProfile();

    this.updateChrome(this.router.url);
    this.router.events
      .pipe(filter((event): event is NavigationEnd => event instanceof NavigationEnd))
      .subscribe((event) => {
        this.updateChrome(event.urlAfterRedirects);
        window.scrollTo({ top: 0 });
      });
  }

  private updateChrome(url: string): void {
    this.showChrome.set(!this.fullscreenRoutes.some(route => url.startsWith(route)));
  }
}
