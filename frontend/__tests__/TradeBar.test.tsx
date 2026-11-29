import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { TradeBar } from "@/components/TradeBar";
import { api } from "@/lib/api";

jest.mock("@/lib/api", () => ({
  api: {
    executeTrade: jest.fn(),
  },
}));

describe("TradeBar", () => {
  const mockOnTradeExecuted = jest.fn();

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders ticker and quantity inputs with buy/sell buttons", () => {
    render(<TradeBar onTradeExecuted={mockOnTradeExecuted} />);
    expect(screen.getByPlaceholderText("Ticker")).toBeInTheDocument();
    expect(screen.getByPlaceholderText("Qty")).toBeInTheDocument();
    expect(screen.getByText("BUY")).toBeInTheDocument();
    expect(screen.getByText("SELL")).toBeInTheDocument();
  });

  it("shows error when fields are empty", async () => {
    render(<TradeBar onTradeExecuted={mockOnTradeExecuted} />);
    fireEvent.click(screen.getByText("BUY"));
    expect(screen.getByText("Enter a valid ticker and quantity")).toBeInTheDocument();
  });

  it("executes a buy trade successfully", async () => {
    (api.executeTrade as jest.Mock).mockResolvedValue({
      trade: { ticker: "AAPL", side: "buy", quantity: 10, price: 191.25 },
      cash_balance: 8087.5,
      position: { ticker: "AAPL", quantity: 10 },
    });

    render(<TradeBar onTradeExecuted={mockOnTradeExecuted} />);
    fireEvent.change(screen.getByPlaceholderText("Ticker"), {
      target: { value: "AAPL" },
    });
    fireEvent.change(screen.getByPlaceholderText("Qty"), {
      target: { value: "10" },
    });
    fireEvent.click(screen.getByText("BUY"));

    await waitFor(() => {
      expect(screen.getByText("Bought 10 AAPL @ $191.25")).toBeInTheDocument();
    });
    expect(mockOnTradeExecuted).toHaveBeenCalled();
  });
});
