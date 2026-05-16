import { useEffect, useState } from "react";

export type UpdateBannerState = {
  available: boolean;
  count: number;
  components: string[];
};

export function useUpdateBanner(): UpdateBannerState {
  const [state, setState] = useState<UpdateBannerState>({ available: false, count: 0, components: [] });

  useEffect(() => {
    let cancelled = false;
    async function check() {
      try {
        const res = await fetch("/api/updates/status");
        if (!res.ok || cancelled) return;
        const data = await res.json();
        const comps: string[] = [];
        for (const c of Object.values(data?.components ?? {}) as any[]) {
          if (c?.update_available) comps.push(c?.name ?? c?.id ?? "");
        }
        if (!cancelled) setState({ available: comps.length > 0, count: comps.length, components: comps });
      } catch { /* ignore */ }
    }
    check();
    const id = setInterval(check, 5 * 60 * 1000); // every 5 min
    return () => { cancelled = true; clearInterval(id); };
  }, []);

  return state;
}
