import { Component, HostListener, OnInit, signal } from '@angular/core';
import { NavigationEnd, Router, RouterLink, RouterLinkActive } from '@angular/router';
import { filter } from 'rxjs';
import { AuthService } from '../../services/auth.service';
import { CategoryService } from '../../services/category.service';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [RouterLink, RouterLinkActive],
  templateUrl: './navbar.html',
  styleUrl: './navbar.css'
})
export class NavbarComponent implements OnInit {
  isScrolled = signal(false);
  isHomePage = signal(true);
  categories = signal<any[]>([]);
  isDropdownOpen = signal(false);
  isMobileMenuOpen = signal(false);

  constructor(
    public authService: AuthService,
    private router: Router,
    private categoryService: CategoryService
  ) {
    this.router.events
      .pipe(filter((e): e is NavigationEnd => e instanceof NavigationEnd))
      .subscribe((e) => {
        const path = e.urlAfterRedirects.split('?')[0];
        this.isHomePage.set(path === '/' || path === '/home');
        this.isDropdownOpen.set(false);
        this.isMobileMenuOpen.set(false);
      });
  }

  ngOnInit(): void {
    this.categoryService.getCategories().subscribe({
      next: (data) => this.categories.set([...data].sort((a, b) => a.name.localeCompare(b.name, 'he'))),
      error: () => { /* התפריט יעבוד גם בלי רשימת הקטגוריות */ }
    });
  }

  toggleDropdown(event: Event): void {
    event.stopPropagation();
    this.isDropdownOpen.update(v => !v);
  }

  toggleMobileMenu(): void {
    this.isMobileMenuOpen.update(v => !v);
  }

  @HostListener('document:click')
  closeDropdown(): void {
    this.isDropdownOpen.set(false);
  }

  @HostListener('window:scroll')
  onWindowScroll(): void {
    this.isScrolled.set(window.scrollY > 50);
  }

  logout(): void {
    this.authService.logout();
    this.router.navigate(['/home']);
  }
}
