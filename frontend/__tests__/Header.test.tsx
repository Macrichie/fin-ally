import { render, screen } from "@testing-library/react";
import { Header } from "@/components/Header";

describe("Header", () => {
  it("renders portfolio value and cash balance", () => {
    render(
      <Header totalValue={12500.5} cashBalance={7500.25} connectionStatus="connected" />
    );
    expect(screen.getByText("FinAlly")).toBeInTheDocument();
    expect(screen.getByText("$12,500.50")).toBeInTheDocument();
    expect(screen.getByText("$7,500.25")).toBeInTheDocument();
  });

  it("waits for quotes before claiming the feed is connected", () => {
    render(
      <Header totalValue={10000} cashBalance={10000} connectionStatus="connected" />
    );
    expect(screen.getByText("Waiting for quotes")).toBeInTheDocument();
  });

  it("shows reconnecting status", () => {
    render(
      <Header totalValue={10000} cashBalance={10000} connectionStatus="reconnecting" />
    );
    expect(screen.getByText("Reconnecting")).toBeInTheDocument();
  });

  it("shows disconnected status", () => {
    render(
      <Header totalValue={10000} cashBalance={10000} connectionStatus="disconnected" />
    );
    expect(screen.getByText("Disconnected")).toBeInTheDocument();
  });

  it("labels simulated data and does not invent a portfolio balance", () => {
    render(<Header totalValue={null} cashBalance={null} connectionStatus="connected"
      market={{ provider: "Simulator", mode: "simulated", status: "receiving", message: null,
        last_quote_at: null, quote_age_seconds: null, last_poll_at: null, tracked_tickers: 0, quoted_tickers: 0 }} />);
    expect(screen.getByText("Simulated data")).toBeInTheDocument();
    expect(screen.queryByText("$10,000.00")).not.toBeInTheDocument();
  });
});
