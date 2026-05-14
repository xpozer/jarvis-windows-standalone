import { useEffect, useRef } from "react";
import type { MouseEvent, ReactNode } from "react";

export interface ModalProps {
  title?: string;
  onClose: () => void;
  children: ReactNode;
  index?: number;
}

export function Modal({ title, onClose, children, index = 0 }: ModalProps) {
  const dialogRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    dialogRef.current?.focus();
  }, []);

  function onBackdropClick(event: MouseEvent<HTMLDivElement>) {
    if (event.target === event.currentTarget) onClose();
  }

  return (
    <div
      className="iron-man-modal-backdrop"
      onMouseDown={onBackdropClick}
      style={{ zIndex: 50 + index }}
    >
      <div
        ref={dialogRef}
        className="iron-man-modal"
        role="dialog"
        aria-modal="true"
        aria-label={title || "Modal"}
        tabIndex={-1}
      >
        <header className="iron-man-modal-header">
          <span className="iron-man-modal-title">{title || ""}</span>
          <button type="button" className="iron-man-modal-close" onClick={onClose} aria-label="Schliessen">
            ×
          </button>
        </header>
        <div className="iron-man-modal-body">{children}</div>
      </div>
    </div>
  );
}
