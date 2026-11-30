import { environment } from '../../environments/environment';

/** תמונת ברירת מחדל כשאין תמונה או שהיא לא נטענה */
export const PLACEHOLDER_IMAGE = 'placeholder.svg';

/** ממיר נתיב שהשרת מחזיר (למשל /static/...) לכתובת מלאה */
export function mediaUrl(path: string | null | undefined): string {
  if (!path) return PLACEHOLDER_IMAGE;
  if (/^(https?:|data:|blob:)/.test(path)) return path;
  return environment.apiUrl + (path.startsWith('/') ? path : '/' + path);
}

/** לשימוש ב-(error) של <img>: מחליף לתמונת ברירת מחדל פעם אחת בלבד */
export function useFallbackImage(event: Event): void {
  const img = event.target as HTMLImageElement;
  if (!img.src.endsWith(PLACEHOLDER_IMAGE)) {
    img.src = PLACEHOLDER_IMAGE;
  }
}
