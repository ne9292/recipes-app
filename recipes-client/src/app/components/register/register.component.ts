import { Component, ChangeDetectorRef } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { CommonModule } from '@angular/common';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [FormsModule, RouterLink, CommonModule],
  templateUrl: './register.component.html',
  styleUrl: './register.component.css'
})
export class RegisterComponent {
  email = '';
  password = '';
  error = '';
  success = '';
  loading = false;

  constructor(
    private authService: AuthService,
    private router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  register(): void {
    if (this.password.length < 6) {
      this.error = 'הסיסמה חייבת להכיל לפחות 6 תווים';
      return;
    }
    this.error = '';
    this.success = '';
    this.loading = true;
    this.authService.register(this.email, this.password).subscribe({
      next: () => {
        this.success = 'נרשמת בהצלחה! מעביר להתחברות...';
        this.loading = false;
        this.cdr.detectChanges();
        setTimeout(() => this.router.navigate(['/login']), 1500);
      },
      error: (err) => {
        this.error = err.error?.error || 'שגיאה בהרשמה';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }
}
