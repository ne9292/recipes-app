import { Component, ElementRef, OnDestroy, OnInit, signal } from '@angular/core';
import { NgTemplateOutlet, Location } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, ActivatedRoute } from '@angular/router';
import { Subscription } from 'rxjs';
import { AuthService } from '../../services/auth.service';

declare const google: any;

const GOOGLE_SCRIPT_SRC = 'https://accounts.google.com/gsi/client';

@Component({
  selector: 'app-auth',
  standalone: true,
  imports: [FormsModule, NgTemplateOutlet],
  templateUrl: './auth.component.html',
  styleUrl: './auth.component.css'
})
export class AuthComponent implements OnInit, OnDestroy {
  isSignUp = signal(false);
  loading = signal(false);
  error = signal('');
  success = signal('');
  googleEnabled = signal(false);

  loginEmail = '';
  loginPassword = '';

  registerUsername = '';
  registerEmail = '';
  registerPassword = '';

  private sub?: Subscription;

  constructor(
    private authService: AuthService,
    private router: Router,
    private route: ActivatedRoute,
    private location: Location,
    private host: ElementRef<HTMLElement>
  ) {
    this.isSignUp.set(this.route.snapshot.routeConfig?.path === 'register');
  }

  ngOnInit(): void {
    this.sub = this.authService.getGoogleClientId().subscribe(clientId => {
      if (clientId) this.initGoogle(clientId);
    });
  }

  ngOnDestroy(): void {
    this.sub?.unsubscribe();
  }

  toggleMode(): void {
    const next = !this.isSignUp();
    this.isSignUp.set(next);
    this.error.set('');
    this.success.set('');
    this.location.replaceState(next ? '/register' : '/login');
  }

  login(): void {
    this.startRequest();
    this.authService.login(this.loginEmail.trim(), this.loginPassword).subscribe({
      next: () => this.router.navigate(['/home']),
      error: (err) => this.fail(err, 'שגיאה בהתחברות')
    });
  }

  register(): void {
    if (this.registerPassword.length < 6) {
      this.error.set('הסיסמה חייבת להכיל לפחות 6 תווים');
      return;
    }
    this.startRequest();
    this.authService.register(this.registerUsername.trim(), this.registerEmail.trim(), this.registerPassword).subscribe({
      next: () => {
        this.loading.set(false);
        this.loginEmail = this.registerEmail.trim();
        this.toggleMode();
        this.success.set('נרשמת בהצלחה! אפשר להתחבר');
      },
      error: (err) => this.fail(err, 'שגיאה בהרשמה')
    });
  }

  // ─── Google ────────────────────────────────────────────────
  googleNotConfigured(): void {
    this.error.set('התחברות עם Google עדיין לא הוגדרה (חסר GOOGLE_CLIENT_ID בשרת)');
  }

  private initGoogle(clientId: string): void {
    this.loadGoogleScript().then(() => {
      google.accounts.id.initialize({
        client_id: clientId,
        callback: (response: { credential: string }) => this.onGoogleCredential(response.credential),
      });
      this.googleEnabled.set(true);
      // מציירים את הכפתור הרשמי בשני הטפסים (התחברות + הרשמה)
      setTimeout(() => {
        this.host.nativeElement.querySelectorAll<HTMLElement>('[data-google-slot]').forEach(el => {
          google.accounts.id.renderButton(el, {
            theme: 'filled_black',
            size: 'large',
            shape: 'pill',
            text: el.dataset['googleSlot'] === 'signup' ? 'signup_with' : 'continue_with',
            locale: 'he',
            width: 260,
          });
        });
      });
    }).catch(() => this.googleEnabled.set(false));
  }

  private onGoogleCredential(credential: string): void {
    this.startRequest();
    this.authService.loginWithGoogle(credential).subscribe({
      next: () => this.router.navigate(['/home']),
      error: (err) => this.fail(err, 'ההתחברות עם Google נכשלה')
    });
  }

  private loadGoogleScript(): Promise<void> {
    if (typeof google !== 'undefined' && google?.accounts?.id) return Promise.resolve();
    return new Promise((resolve, reject) => {
      const existing = document.querySelector<HTMLScriptElement>(`script[src="${GOOGLE_SCRIPT_SRC}"]`);
      const script = existing ?? document.createElement('script');
      script.addEventListener('load', () => resolve());
      script.addEventListener('error', () => reject());
      if (!existing) {
        script.src = GOOGLE_SCRIPT_SRC;
        script.async = true;
        document.head.appendChild(script);
      }
    });
  }

  // ─── עזרים ─────────────────────────────────────────────────
  private startRequest(): void {
    this.loading.set(true);
    this.error.set('');
    this.success.set('');
  }

  private fail(err: any, fallback: string): void {
    this.loading.set(false);
    this.error.set(err?.error?.error || fallback);
  }
}
