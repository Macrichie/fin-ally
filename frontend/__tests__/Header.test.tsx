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

  it("shows connected status", () => {
    render(
      <Header totalValue={10000} cashBalance={10000} connectionStatus="connected" />
    );
    expect(screen.getByText("Live")).toBeInTheDocument();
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
});
