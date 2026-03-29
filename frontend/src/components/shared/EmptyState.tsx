interface EmptyStateProps {
  title: string;
  message: string;
}

export function EmptyState({ title, message }: EmptyStateProps) {
  return (
    <div className="empty-state">
      <div>
        <p className="eyebrow">Nothing here yet</p>
        <h3>{title}</h3>
        <p>{message}</p>
      </div>
    </div>
  );
}
