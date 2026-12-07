"use client";

import type { ConnectionStatus } from "@/lib/hooks/usePriceStream";
import type { MarketStatus } from "@/lib/types";

interface HeaderProps {
  totalValue: number | null;
  cashBalance: number | null;
  connectionStatus: ConnectionStatus;
  market?: MarketStatus | null;
}

const statusLabels: Record<ConnectionStatus, string> = {
  connected: "Connected", reconnecting: "Reconnecting", disconnected: "Disconnected",
};
const money = (value: number | null) => value === null ? "—" : value.toLocaleString("en-US", { style: "currency", currency: "USD" });

export function Header({ totalValue, cashBalance, connectionStatus, market }: HeaderProps) {
  const healthy = connectionStatus === "connected" && market?.status === "receiving";
  const label = connectionStatus !== "connected" ? statusLabels[connectionStatus]
    : market?.status === "error" ? "Feed unavailable"
    : !market || market.status === "waiting" ? "Waiting for quotes"
    : market.mode === "simulated" ? "Simulated data" : "Connected";
  return (
    <header className="terminal-header">
      <div className="terminal-brand">
        <h1><span>FinAlly</span> Terminal</h1>
        <p>AI Trading Workstation</p>
      </div>
      <div className="header-summary">
        <div className="header-metric"><span>Portfolio</span><strong>{money(totalValue)}</strong></div>
        <div className="header-metric cash-metric"><span>Cash</span><strong>{money(cashBalance)}</strong></div>
        <div className="header-connection" title={market?.message ?? undefined}>
          <span className={`connection-dot ${healthy ? "is-connected" : "is-waiting"}`} />
          <span>{label}</span>
        </div>
      </div>
    </header>
  );
}
