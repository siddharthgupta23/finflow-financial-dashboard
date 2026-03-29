export type AccountType = "checking" | "savings" | "credit" | "cash" | "investment";

export type TransactionType = "income" | "expense" | "transfer";

export type Category =
  | "housing"
  | "food"
  | "transport"
  | "utilities"
  | "health"
  | "entertainment"
  | "shopping"
  | "education"
  | "income"
  | "transfer"
  | "savings"
  | "other";

export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
  };
}

export interface ApiSuccess<TData, TMeta = Record<string, never>> {
  data: TData;
  meta: TMeta;
}

export interface Account {
  id: number;
  name: string;
  account_type: AccountType;
  balance: string;
  currency: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateAccountInput {
  name: string;
  account_type: AccountType;
  balance: string;
  currency: string;
}

export interface UpdateAccountInput {
  name?: string;
  currency?: string;
}

export interface Transaction {
  id: number;
  account_id: number;
  transfer_account_id: number | null;
  transaction_type: TransactionType;
  category: Category;
  description: string;
  amount: string;
  transaction_date: string;
  merchant: string | null;
  notes: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateTransactionInput {
  account_id: number;
  transfer_account_id?: number | null;
  transaction_type: TransactionType;
  category: Category;
  description: string;
  amount: string;
  transaction_date: string;
  merchant?: string;
  notes?: string;
}

export interface TransactionQueryParams {
  account_id?: number;
  category?: Category;
  transaction_type?: TransactionType;
  month?: number;
  year?: number;
  limit?: number;
}

export interface Budget {
  id: number;
  category: Category;
  amount: string;
  year: number;
  month: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateBudgetInput {
  category: Exclude<Category, "income" | "transfer">;
  amount: string;
  year: number;
  month: number;
}

export interface UpdateBudgetInput {
  amount: string;
}

export interface DashboardSummary {
  total_balance: string;
  total_income: string;
  total_expenses: string;
  net_flow: string;
  budgets_used: number;
  budgets_total: number;
}

export interface DashboardCategorySpend {
  category: Category;
  amount: string;
}

export interface DashboardBudgetProgress {
  category: Category;
  amount: string;
  spent: string;
  remaining: string;
  percent_used: number;
}

export interface DashboardTrendPoint {
  label: string;
  income: string;
  expenses: string;
}

export interface DashboardSummaryResponse {
  summary: DashboardSummary;
  spending_by_category: DashboardCategorySpend[];
  budget_progress: DashboardBudgetProgress[];
  monthly_trend: DashboardTrendPoint[];
  recent_transactions: Transaction[];
}

export interface AICategorizeInput {
  description: string;
  merchant?: string;
  amount?: string;
}

export interface AICategorizeResult {
  category: Category;
  confidence: number;
  reasoning: string;
}

export const CATEGORIES: Category[] = [
  "housing",
  "food",
  "transport",
  "utilities",
  "health",
  "entertainment",
  "shopping",
  "education",
  "income",
  "transfer",
  "savings",
  "other",
];

export const BUDGET_CATEGORIES: Exclude<Category, "income" | "transfer">[] = [
  "housing",
  "food",
  "transport",
  "utilities",
  "health",
  "entertainment",
  "shopping",
  "education",
  "savings",
  "other",
];
