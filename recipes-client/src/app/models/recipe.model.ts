export type KosherType = 'dairy' | 'meat' | 'parve';

export const KOSHER_TYPES: { value: KosherType; label: string; icon: string }[] = [
  { value: 'dairy', label: 'חלבי', icon: '🥛' },
  { value: 'meat',  label: 'בשרי', icon: '🥩' },
  { value: 'parve', label: 'פרווה', icon: '🌿' },
];

export function kosherLabel(type: KosherType | null | undefined): string {
  const t = KOSHER_TYPES.find(k => k.value === type);
  return t ? `${t.icon} ${t.label}` : '';
}

export interface Ingredient {
  product: string;
  amount: number | null;
  unit: string;
}

export interface Recipe {
  id: number;
  title: string;
  instructions: string;
  type: KosherType | null;
  category_id: number;
  category_name?: string | null;
  user_id: number;
  author_name?: string;
  image_path: string;
  all_image_paths: string[];
  prep_time?: number;
  views?: number;
  ingredients?: Ingredient[];
  likes_count?: number;
  is_liked?: boolean;
  is_favorited?: boolean;
}
