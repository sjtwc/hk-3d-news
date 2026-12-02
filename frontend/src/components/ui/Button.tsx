import type { ButtonHTMLAttributes, ReactNode } from "react";

type Variant = "default" | "primary" | "danger";

export function Button({
  variant = "default",
  children,
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant; children: ReactNode }) {
  const className = variant === "default" ? "btn" : `btn btn--${variant}`;
  return (
    <button type="button" className={className} {...props}>
      {children}
    </button>
  );
}
