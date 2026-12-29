import React from "react";
import { cn } from "../../lib/cn.js";

const FIELD_CLASS =
  "w-full bg-surface-1 border border-border-subtle rounded-lg px-3.5 py-2.5 text-[14px] text-primary placeholder:text-faint outline-none transition-colors focus:border-accent focus:ring-1 focus:ring-accent/40";

export function TextField({ label, hint, className, id, leadingIcon, trailingSlot, ...props }) {
  const inputId = id || props.name;
  return (
    <div className={className}>
      {label && (
        <label htmlFor={inputId} className="block text-[12.5px] font-medium text-secondary-text mb-1.5">
          {label}
        </label>
      )}
      <div className="relative">
        {leadingIcon}
        <input
          id={inputId}
          className={cn(FIELD_CLASS, leadingIcon && "pl-9", trailingSlot && "pr-10")}
          {...props}
        />
        {trailingSlot}
      </div>
      {hint}
    </div>
  );
}

export function TextArea({ label, className, id, ...props }) {
  const areaId = id || props.name;
  return (
    <div className={className}>
      {label && (
        <label htmlFor={areaId} className="block text-[12.5px] font-medium text-secondary-text mb-1.5">
          {label}
        </label>
      )}
      <textarea id={areaId} className={FIELD_CLASS} {...props} />
    </div>
  );
}
