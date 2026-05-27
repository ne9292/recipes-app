import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { AuthService } from '../../services/auth.service';

interface AppUser {
  id: number;
  email: string;
  role: string;
  is_approved_uploader: boolean;
  pending_promotion: boolean;
}

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './admin.component.html',
  styleUrl: './admin.component.css'
})
export class AdminComponent implements OnInit {
  users: AppUser[] = [];
  loading = false;
  message = '';
  error = '';

  constructor(
    public authService: AuthService,
    private router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    if (!this.authService.isAdmin()) {
      this.router.navigate(['/recipes']);
      return;
    }
    this.loadUsers();
  }

  loadUsers(): void {
    this.loading = true;
    this.error = '';
    this.authService.getAllUsers().subscribe({
      next: (data) => {
        this.users = data;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.error = err.error?.error || 'שגיאה בטעינת משתמשים';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  approve(userId: number): void {
    this.authService.approveUploader(userId).subscribe({
      next: (res: any) => {
        this.message = res.message;
        this.loadUsers();
      },
      error: (err) => {
        this.message = err.error?.error || 'שגיאה באישור';
        this.cdr.detectChanges();
      }
    });
  }

  goBack(): void {
    this.router.navigate(['/recipes']);
  }
}
