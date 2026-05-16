import { useEffect, useState } from "react";

export function useApprovalBadge(): number {
  const [count, setCount] = useState(0);

  useEffect(() => {
    let cancelled = false;
    function poll() {
      fetch("/api/approvals?status=pending&limit=5")
        .then((res) => (res.ok ? res.json() : null))
        .then((data) => {
          if (cancelled) return;
          const items = Array.isArray(data?.approvals) ? data.approvals : [];
          setCount(items.length);
        })
        .catch(() => {});
    }
    poll();
    const id = setInterval(poll, 30_000);
    return () => {
      cancelled = true;
      clearInterval(id);
    };
  }, []);

  return count;
}
