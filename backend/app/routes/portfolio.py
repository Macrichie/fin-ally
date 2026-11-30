"""Portfolio and trade API routes."""

from __future__ import annotations

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from app.models import (
    PortfolioResponse,
    PositionDetail,
    SnapshotOut,
    TradeDetail,
    TradeOut,
    TradeRequest,
    TradeResponse,
)

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


def _build_position_detail(pos, current_price: float) -> PositionDetail:
    unrealized = round((current_price - pos.avg_cost) * pos.quantity, 2)
    pnl_pct = round((current_price - pos.avg_cost) / pos.avg_cost * 100, 2) if pos.avg_cost else 0.0
    return PositionDetail(
        ticker=pos.ticker,
        quantity=pos.quantity,
        avg_cost=round(pos.avg_cost, 2),
        current_price=current_price,
        unrealized_pnl=unrealized,
        pnl_percent=pnl_pct,
        market_value=round(current_price * pos.quantity, 2),
    )


def _compute_portfolio_value(db, cache) -> float:
    """Compute total portfolio value = cash + sum(position_qty * current_price)."""
    profile = db.get_user_profile()
    total = profile.cash_balance
    for pos in db.get_positions():
        price = cache.get_price(pos.ticker)
        if price is not None:
            total += pos.quantity * price
        else:
            total += pos.quantity * pos.avg_cost
    return round(total, 2)


def record_snapshot(db, cache) -> None:
    """Record a portfolio value snapshot."""
    total = _compute_portfolio_value(db, cache)
    db.create_snapshot(total)


@router.get("", response_model=PortfolioResponse)
async def get_portfolio(request: Request):
    db = request.app.state.db
    cache = request.app.state.price_cache
    profile = db.get_user_profile()
    positions = db.get_positions()

    details = []
    total_position_value = 0.0
    total_unrealized = 0.0
    for pos in positions:
        price = cache.get_price(pos.ticker)
        if price is None:
            price = pos.avg_cost
        detail = _build_position_detail(pos, price)
        details.append(detail)
        total_position_value += pos.quantity * price
        total_unrealized += detail.unrealized_pnl

    return PortfolioResponse(
        positions=details,
        cash_balance=round(profile.cash_balance, 2),
        total_value=round(profile.cash_balance + total_position_value, 2),
        unrealized_pnl=round(total_unrealized, 2),
    )


@router.post("/trade", response_model=TradeResponse)
async def execute_trade(body: TradeRequest, request: Request):
    db = request.app.state.db
    cache = request.app.state.price_cache

    ticker = body.ticker.upper().strip()
    side = body.side.lower().strip()
    quantity = body.quantity

    # Validation
    if side not in ("buy", "sell"):
        return JSONResponse(status_code=400, content={"error": "Invalid side", "detail": {"side": side, "valid": ["buy", "sell"]}})
    if quantity <= 0:
        return JSONResponse(status_code=400, content={"error": "Quantity must be positive", "detail": {"quantity": quantity}})
    if not isinstance(quantity, int):
        return JSONResponse(status_code=400, content={"error": "Quantity must be a whole number", "detail": {"quantity": quantity}})

    current_price = cache.get_price(ticker)
    if current_price is None:
        return JSONResponse(status_code=404, content={"error": "Ticker not found", "detail": {"ticker": ticker}})

    profile = db.get_user_profile()

    if side == "buy":
        cost = round(current_price * quantity, 2)
        if cost > profile.cash_balance:
            return JSONResponse(status_code=400, content={
                "error": "Insufficient cash",
                "detail": {"required": cost, "available": round(profile.cash_balance, 2)},
            })
        # Update cash
        new_balance = round(profile.cash_balance - cost, 2)
        db.update_cash_balance(new_balance)

        # Update or create position with weighted average cost
        existing = db.get_position(ticker)
        if existing:
            total_qty = existing.quantity + quantity
            new_avg = round((existing.avg_cost * existing.quantity + current_price * quantity) / total_qty, 4)
            pos = db.upsert_position(ticker, total_qty, new_avg)
        else:
            pos = db.upsert_position(ticker, quantity, current_price)

    else:  # sell
        existing = db.get_position(ticker)
        if not existing:
            return JSONResponse(status_code=400, content={
                "error": "No position to sell",
                "detail": {"ticker": ticker},
            })
        if quantity > existing.quantity:
            return JSONResponse(status_code=400, content={
                "error": "Insufficient shares",
                "detail": {"requested": quantity, "available": existing.quantity},
            })

        proceeds = round(current_price * quantity, 2)
        new_balance = round(profile.cash_balance + proceeds, 2)
        db.update_cash_balance(new_balance)

        remaining = existing.quantity - quantity
        if remaining == 0:
            db.delete_position(ticker)
            pos = None
        else:
            pos = db.upsert_position(ticker, remaining, existing.avg_cost)

    # Record trade
    trade = db.create_trade(ticker, side, quantity, current_price)

    # Snapshot after trade
    record_snapshot(db, cache)

    # Build response
    trade_detail = TradeDetail(
        id=trade.id, ticker=trade.ticker, side=trade.side,
        quantity=trade.quantity, price=trade.price, executed_at=trade.executed_at,
    )
    position_detail = None
    if side == "buy":
        position_detail = _build_position_detail(pos, current_price)
    elif pos is not None:
        position_detail = _build_position_detail(pos, current_price)

    updated_profile = db.get_user_profile()
    return TradeResponse(
        trade=trade_detail,
        cash_balance=round(updated_profile.cash_balance, 2),
        position=position_detail,
    )


@router.get("/history")
async def get_portfolio_history(request: Request, limit: int = Query(default=500, ge=1, le=5000)):
    db = request.app.state.db
    snapshots = db.get_snapshots(limit=limit)
    return [SnapshotOut(id=s.id, total_value=s.total_value, recorded_at=s.recorded_at) for s in snapshots]


@router.get("/trades")
async def get_trade_history(request: Request, limit: int = Query(default=50, ge=1, le=500)):
    db = request.app.state.db
    trades = db.get_trades(limit=limit)
    return [TradeOut(id=t.id, ticker=t.ticker, side=t.side, quantity=t.quantity, price=t.price, executed_at=t.executed_at) for t in trades]
