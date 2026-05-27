export interface Recipe {
  id: number;
  title: string;
  instructions: string;
  type: string;
  user_id: number;
  image_path: string;
  all_image_paths: string[];
  prep_time?: number;
  match_score?: number;
  match_ratio?: number;
  matched_ingredients?: string[];
  ingredients?: Ingredient[];
}

export interface Ingredient {
  product: string;
  amount: number;
  unit: string;
}
