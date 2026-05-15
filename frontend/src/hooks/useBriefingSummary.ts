import { useEffect, useState } from "react";

type BriefingSummary = {
  taskCount: number;
  overdueCount: number;
  emailCount: number;
};

export function useBriefingSummary() {
  const [briefingSummary, setBriefingSummary] = useState<BriefingSummary | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetch("/api/briefing/today")
      .then((res) => {
        if (!res.ok) throw new Error();
        return res.json();
      })
      .then((data) => {
        if (cancelled) return;
        setBriefingSummary({
          taskCount: Array.isArray(data?.tasks?.due_today) ? data.tasks.due_today.length : 0,
          overdueCount: Array.isArray(data?.tasks?.overdue) ? data.tasks.overdue.length : 0,
          emailCount: typeof data?.email?.count === "number" ? data.email.count : 0,
        });
      })
      .catch(() => {});
    return () => { cancelled = true; };
  }, []);

  return briefingSummary;
}
