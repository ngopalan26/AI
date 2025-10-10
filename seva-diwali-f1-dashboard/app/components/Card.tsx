import { PropsWithChildren } from "react";

type CardProps = PropsWithChildren<{
  title?: string;
  badge?: string | number;
}>;

export function Card({ title, badge, children }: CardProps) {
  return (
    <div className="rounded-lg border border-white/10 p-4">
      {(title || badge) && (
        <div className="flex items-center justify-between mb-2">
          {title ? <h3 className="font-medium">{title}</h3> : <div />}
          {badge !== undefined ? <span className="badge">{badge}</span> : null}
        </div>
      )}
      {children}
    </div>
  );
}
