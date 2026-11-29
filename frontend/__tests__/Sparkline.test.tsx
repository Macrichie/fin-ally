import { render, screen } from "@testing-library/react";
import { Sparkline } from "@/components/Sparkline";

describe("Sparkline", () => {
  it("renders nothing with less than 2 data points", () => {
    const { container } = render(<Sparkline data={[100]} />);
    expect(container.querySelector("svg")).toBeNull();
  });

  it("renders an SVG with valid data", () => {
    const { container } = render(<Sparkline data={[100, 102, 101, 105]} />);
    const svg = container.querySelector("svg");
    expect(svg).toBeInTheDocument();
    expect(svg?.querySelector("polyline")).toBeInTheDocument();
  });

  it("uses green stroke for upward trend", () => {
    const { container } = render(<Sparkline data={[100, 110]} />);
    const polyline = container.querySelector("polyline");
    expect(polyline?.getAttribute("stroke")).toBe("#3fb950");
  });

  it("uses red stroke for downward trend", () => {
    const { container } = render(<Sparkline data={[110, 100]} />);
    const polyline = container.querySelector("polyline");
    expect(polyline?.getAttribute("stroke")).toBe("#f85149");
  });
});
