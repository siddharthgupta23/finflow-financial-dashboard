import type { Category } from "../../types";
import { cn } from "../../utils/cn";

interface CategoryBadgeProps {
  category: Category;
}

export function CategoryBadge({ category }: CategoryBadgeProps) {
  return (
    <span className={cn("category-badge", `category-${category}`)}>
      {category}
    </span>
  );
}
