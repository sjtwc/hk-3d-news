export function Skeleton({ lines = 3 }: { lines?: number }) {
  return (
    <div className="stack" aria-hidden="true">
      {Array.from({ length: lines }, (_, index) => (
        <div
          key={index}
          style={{
            height: 16,
            width: `${90 - index * 12}%`,
            borderRadius: 6,
            background: "var(--color-surface-raised)",
          }}
        />
      ))}
    </div>
  );
}
