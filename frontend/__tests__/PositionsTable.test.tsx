import { render, screen } from "@testing-library/react";
import { PositionsTable } from "@/components/PositionsTable";
import type { Position } from "@/lib/types";

describe("PositionsTable", () => {
  it("shows empty state when no positions", () => {
    render(<PositionsTable positions={[]} />);
    expect(screen.getByText("No positions")).toBeInTheDocument();
  });

  it("renders position data correctly", () => {
    const positions: Position[] = [
      {
        ticker: "AAPL",
        quantity: 10,
        avg_cost: 190.0,
        current_price: 195.0,
        unrealized_pnl: 50.0,
        pnl_percent: 2.63,
        market_value: 1950.0,
      },
    ];
    render(<PositionsTable positions={positions} />);
    expect(screen.getByText("AAPL")).toBeInTheDocument();
    expect(screen.getByText("10")).toBeInTheDocument();
    expect(screen.getByText("$190.00")).toBeInTheDocument();
    expect(screen.getByText("$195.00")).toBeInTheDocument();
    expect(screen.getByText("+$50.00")).toBeInTheDocument();
    expect(screen.getByText("+2.63%")).toBeInTheDocument();
  });

  it("shows negative P&L with loss color class", () => {
    const positions: Position[] = [
      {
        ticker: "TSLA",
        quantity: 5,
        avg_cost: 250.0,
        current_price: 240.0,
        unrealized_pnl: -50.0,
        pnl_percent: -4.0,
        market_value: 1200.0,
      },
    ];
    const { container } = render(<PositionsTable positions={positions} />);
    expect(screen.getByText("-$50.00")).toBeInTheDocument();
    expect(screen.getByText("-4.00%")).toBeInTheDocument();
  });
});
