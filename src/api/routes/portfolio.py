from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.db.models import PortfolioHolding, User
from src.api.schemas.investment_schema import PortfolioHoldingCreate, PortfolioHoldingOut
from src.services.investment_providers import YahooFinanceProvider
from src.api.schemas.investment_schema import (
    PortfolioSummaryOut,
    PortfolioSummaryItem,
    PortfolioTotals,
)
from src.middleware.auth_middleware import get_current_user

router = APIRouter(tags=["Portfolio"])
provider = YahooFinanceProvider()


@router.get("/summary", response_model=PortfolioSummaryOut)
def get_portfolio_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    uid = current_user.id

    holdings = (
        db.query(PortfolioHolding)
        .filter(PortfolioHolding.user_id == uid)
        .all()
    )

    # Nothing yet -> return empty summary
    if not holdings:
        return {"items": [], "totals": {
            "cost_basis": 0.0,
            "market_value": 0.0,
            "profit_loss": 0.0,
            "currency": "EUR",
        }}

    symbols = [h.symbol.upper().strip() for h in holdings]
    prices = provider.fetch_latest_prices(symbols)

    items_out = []
    total_cost = 0.0
    total_mv = 0.0

    for h in holdings:
        qty = float(h.quantity)
        avg = float(h.avg_cost)

        cost_basis = qty * avg
        sym =  h.symbol.upper().strip()
        last_price = prices.get(sym)

        if last_price is None:
            last_price = None

        market_value = qty * float(last_price) if last_price is not None else cost_basis
        profit_loss = market_value - cost_basis
        profit_loss_pct = (profit_loss / cost_basis * 100.0) if cost_basis > 0 else 0.0

        total_cost += cost_basis
        total_mv += market_value

        items_out.append({
            "id": h.id,
            "symbol": h.symbol,
            "quantity": qty,
            "avg_cost": avg,
            "currency": h.currency,
            "last_price": float(last_price) if last_price is not None else None,

            "cost_basis": cost_basis,
            "market_value": market_value,
            "profit_loss": profit_loss,
            "profit_loss_pct": profit_loss_pct,
        })

    total_pl = total_mv - total_cost
    total_pl_pct = (total_pl / total_cost * 100.0) if total_cost > 0 else 0.0

    return {
        "items": items_out,
        "totals": {
            "cost_basis": total_cost,
            "market_value": total_mv,
            "profit_loss": total_pl,
            "profit_loss_pct": total_pl_pct,
            "currency": "EUR",
        }
    }


@router.get("/holdings", response_model=list[PortfolioHoldingOut])
def list_holdings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    uid = current_user.id
    rows = db.query(PortfolioHolding).filter(PortfolioHolding.user_id == uid).all()
    return rows

@router.post("/holdings", response_model=PortfolioHoldingOut)
def add_holding(payload: PortfolioHoldingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    uid = current_user.id

    row = PortfolioHolding(
        user_id=uid,
        symbol=payload.symbol.upper().strip(),
        quantity=payload.quantity,
        avg_cost=payload.avg_cost,
        currency=payload.currency.upper().strip(),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

@router.delete("/holdings/{holding_id}")
def delete_holding(holding_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    uid = current_user.id
    row = (
        db.query(PortfolioHolding)
        .filter(PortfolioHolding.id == holding_id, PortfolioHolding.user_id == uid)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Holding not found")
    db.delete(row)
    db.commit()
    return {"ok": True}
