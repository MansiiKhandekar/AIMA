"""
Signal Service — CRUD operations for breakout signals.
"""
from typing import List, Optional

from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.signal import BreakoutSignal
from app.models.outcome import SignalOutcome
from app.schemas.signal import SignalFilterParams, OutcomeCreateSchema


class SignalService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_signals(self, filters: SignalFilterParams) -> tuple[List[BreakoutSignal], int]:
        """Return filtered, paginated signals and total count."""
        query = (
            select(BreakoutSignal)
            .where(BreakoutSignal.status == filters.status)
            .where(BreakoutSignal.final_confidence >= filters.min_confidence)
            .where(BreakoutSignal.false_breakout_probability <= filters.max_false_breakout)
        )
        if filters.sentiment:
            query = query.where(BreakoutSignal.sentiment_label == filters.sentiment.upper())
        if filters.risk:
            query = query.where(BreakoutSignal.risk_label == filters.risk.upper())

        # Count total before pagination
        count_q = select(func.count()).select_from(query.subquery())
        total = (await self.db.execute(count_q)).scalar_one()

        # Apply sort and pagination
        sort_col = getattr(BreakoutSignal, filters.sort_by, BreakoutSignal.final_confidence)
        query = query.order_by(desc(sort_col)).offset(filters.offset).limit(filters.limit)

        result = await self.db.execute(query)
        return result.scalars().all(), total

    async def get_signal_by_id(self, signal_id: str) -> Optional[BreakoutSignal]:
        result = await self.db.execute(
            select(BreakoutSignal).where(BreakoutSignal.id == signal_id)
        )
        return result.scalar_one_or_none()

    async def get_latest_signals(self, limit: int = 20) -> List[BreakoutSignal]:
        """Get signals from the most recent completed pipeline run."""
        result = await self.db.execute(
            select(BreakoutSignal)
            .where(BreakoutSignal.status == "active")
            .order_by(desc(BreakoutSignal.final_confidence))
            .limit(limit)
        )
        return result.scalars().all()

    async def record_outcome(
        self, signal_id: str, outcome_data: OutcomeCreateSchema
    ) -> Optional[SignalOutcome]:
        """Record the actual outcome for a signal (for the confidence optimizer)."""
        signal = await self.get_signal_by_id(signal_id)
        if not signal:
            return None

        outcome = SignalOutcome(
            signal_id=signal_id,
            ticker=signal.ticker,
            price_at_signal=signal.current_price,
            **outcome_data.model_dump(exclude_none=True),
        )
        self.db.add(outcome)
        await self.db.flush()
        return outcome
