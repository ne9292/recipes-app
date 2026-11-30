import { Component, OnInit, signal, computed } from '@angular/core';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';
import { CategoriesComponent } from '../categories/categories.component';
import { RecipeListComponent } from '../recipe-list/recipe-list.component';

interface AppUser {
  id: number;
  email: string;
  username: string | null;
  role: string;
  is_approved_uploader: boolean;
  pending_promotion: boolean;
}

type AdminTab = 'users' | 'categories' | 'recipes';

const ROLE_LABELS: Record<string, string> = {
  admin: 'מנהל',
  uploader: 'משתף מתכונים',
  reader: 'קורא',
};

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [RouterLink, CategoriesComponent, RecipeListComponent],
  templateUrl: './admin.component.html',
  styleUrl: './admin.component.css'
})
export class AdminComponent implements OnInit {
  activeTab = signal<AdminTab>('users');
  users = signal<AppUser[]>([]);
  loading = signal(false);
  message = signal('');
  error = signal('');

  /** בקשות ממתינות מוצגות ראשונות */
  readonly sortedUsers = computed(() =>
    [...this.users()].sort((a, b) => Number(b.pending_promotion) - Number(a.pending_promotion))
  );
  readonly pendingCount = computed(() => this.users().filter(u => u.pending_promotion).length);

  constructor(
    private authService: AuthService,
    private route: ActivatedRoute,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.route.queryParamMap.subscribe(params => {
      const tab = params.get('tab') as AdminTab | null;
      this.activeTab.set(tab === 'categories' || tab === 'recipes' ? tab : 'users');
    });
    this.loadUsers();
  }

  setTab(tab: AdminTab): void {
    this.router.navigate([], { queryParams: { tab }, replaceUrl: true });
  }

  loadUsers(): void {
    this.loading.set(true);
    this.error.set('');
    this.authService.getAllUsers().subscribe({
      next: (data) => { this.users.set(data); this.loading.set(false); },
      error: (err) => { this.error.set(err.error?.error || 'שגיאה בטעינת משתמשים'); this.loading.set(false); }
    });
  }

  approve(user: AppUser): void {
    this.authService.approveUploader(user.id).subscribe({
      next: (res: any) => { this.message.set(res.message); this.loadUsers(); },
      error: (err) => this.error.set(err.error?.error || 'שגיאה באישור')
    });
  }

  roleLabel(role: string): string {
    return ROLE_LABELS[role?.toLowerCase()] ?? role;
  }
}
