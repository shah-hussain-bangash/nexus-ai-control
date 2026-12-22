import type { ReactNode } from "react";

export function QuotationTable({ label, children }: { label: string; children: ReactNode }) {
  return <div className="quotation-table-scroll" role="region" aria-label={label} tabIndex={0}>
    {children}
  </div>;
}
