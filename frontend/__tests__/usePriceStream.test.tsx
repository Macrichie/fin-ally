import { act, renderHook } from "@testing-library/react";
import { usePriceStream } from "@/lib/hooks/usePriceStream";

describe("market quote stream", () => {
  const original = global.EventSource;
  let stream: { close: jest.Mock; onopen: () => void; onerror: () => void; onmessage: (event: { data: string }) => void };
  const quote = { ticker: "AAPL", price: 210, previous_price: 209, timestamp: 1707580800,
    change: 10, change_percent: 5, direction: "up" };

  beforeEach(() => {
    stream = { close: jest.fn(), onopen: () => {}, onerror: () => {}, onmessage: () => {} };
    global.EventSource = jest.fn(() => stream) as unknown as typeof EventSource;
  });
  afterAll(() => { global.EventSource = original; });

  it("keeps provider timestamps and ignores repeated or older snapshots", () => {
    const { result } = renderHook(() => usePriceStream());
    act(() => stream.onmessage({ data: JSON.stringify([quote]) }));
    act(() => stream.onmessage({ data: JSON.stringify([quote]) }));
    act(() => stream.onmessage({ data: JSON.stringify([{ ...quote, price: 200, timestamp: quote.timestamp - 1 }]) }));
    expect(result.current.history.AAPL).toEqual([{ time: quote.timestamp, value: 210 }]);
    expect(result.current.sparklines.AAPL).toEqual([210]);
    expect(result.current.prices.AAPL.price).toBe(210);
  });

  it("updates a same-second quote without duplicate chart timestamps", () => {
    const { result } = renderHook(() => usePriceStream());
    act(() => stream.onmessage({ data: JSON.stringify([quote]) }));
    act(() => stream.onmessage({ data: JSON.stringify([{ ...quote, price: 211, timestamp: quote.timestamp + 0.5 }]) }));
    expect(result.current.history.AAPL).toEqual([{ time: quote.timestamp, value: 211 }]);
  });

  it("retains the last quote during reconnect and closes the stream on unmount", () => {
    const { result, unmount } = renderHook(() => usePriceStream());
    act(() => { stream.onopen(); stream.onmessage({ data: JSON.stringify([quote]) }); });
    expect(result.current.status).toBe("connected");
    act(() => stream.onerror());
    expect(result.current.status).toBe("reconnecting");
    expect(result.current.prices.AAPL.price).toBe(210);
    unmount();
    expect(stream.close).toHaveBeenCalled();
  });
});
