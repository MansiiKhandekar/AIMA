"""
Explainability Agent — Service
Generates concise, institutional-style market reasoning reports.
"""
from typing import Any, Dict, List

from app.agents.base_agent import BaseAgent


class ExplainabilityAgent(BaseAgent):
    """
    Agent 5: Transforms technical signals and false breakout probabilities
    into a structured institutional-grade reasoning report.
    """

    name = "ExplainabilityAgent"

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate reasoning reports for all candidates.

        Reads:  state['breakout_candidates'], state['false_breakout_scores']
        Writes: state['reasoning_reports']
        """
        candidates: List[dict] = state.get("breakout_candidates", [])
        fb_scores: Dict[str, dict] = state.get("false_breakout_scores", {})
        reports: Dict[str, dict] = {}

        for candidate in candidates:
            ticker = candidate["ticker"]
            fb = fb_scores.get(ticker, {})

            # Extract inputs
            breakout_confidence = candidate.get("raw_confidence", 0.5)
            breakout_detected = True  # By definition, if in candidates list
            false_breakout_prob = fb.get("false_breakout_probability", 0.5)
            
            # Determine momentum strength
            momentum_score = candidate.get("momentum_score", 0.5)
            if momentum_score >= 0.7:
                momentum_strength = "strong"
            elif momentum_score >= 0.4:
                momentum_strength = "medium"
            else:
                momentum_strength = "weak"
                
            warning_signals = fb.get("risk_flags", [])

            # Generate reasoning details
            report_dict = self.generate_reasoning(
                ticker=ticker,
                breakout_confidence=breakout_confidence,
                breakout_detected=breakout_detected,
                false_breakout_prob=false_breakout_prob,
                momentum_strength=momentum_strength,
                warning_signals=warning_signals,
            )
            reports[ticker] = report_dict

        state["reasoning_reports"] = reports
        return state

    def generate_reasoning(
        self,
        ticker: str,
        breakout_confidence: float,
        breakout_detected: bool,
        false_breakout_prob: float,
        momentum_strength: str,
        warning_signals: List[str],
    ) -> Dict[str, Any]:
        """
        Produce a structured explanation for a breakout signal.
        """
        # Determine overall quality
        # High confidence (>0.70) + low false breakout (<0.35) -> Strong
        # High confidence + high false breakout (>0.55) -> Weak
        # Low confidence (<0.50) -> Weak
        # Otherwise -> Moderate
        if breakout_confidence > 0.70 and false_breakout_prob < 0.35:
            overall_signal_quality = "Strong"
        elif breakout_confidence > 0.70 and false_breakout_prob >= 0.55:
            overall_signal_quality = "Weak"
        elif breakout_confidence < 0.50:
            overall_signal_quality = "Weak"
        else:
            overall_signal_quality = "Moderate"

        # Determine confidence interpretation
        if breakout_confidence >= 0.75:
            confidence_interpretation = "High confidence"
        elif breakout_confidence >= 0.50:
            confidence_interpretation = "Moderate confidence"
        else:
            confidence_interpretation = "Low confidence"

        # Formulate risk assessment
        if false_breakout_prob >= 0.75:
            risk_assessment = "Critical false breakout risk. Severe caution advised."
        elif false_breakout_prob >= 0.55:
            risk_assessment = "Caution advised due to instability signals."
        elif false_breakout_prob >= 0.30:
            risk_assessment = "Moderate risk. Standard monitoring recommended."
        else:
            risk_assessment = "Low false breakout risk profile."

        # Construct market summary
        summary_parts = []
        if breakout_detected:
            summary_parts.append(
                f"Asset shows {momentum_strength} upward momentum and has cleared recent resistance."
            )
        
        if warning_signals:
            # Clean and sanitize risk descriptions for summary narrative
            warnings_cleaned = [w.replace(" — ", " ") for w in warning_signals]
            warnings_joined = "; ".join([w.lower() for w in warnings_cleaned[:3]])
            summary_parts.append(
                f"However, risk indicators suggest caution: {warnings_joined}."
            )
        else:
            summary_parts.append(
                "Technical confirmation is clean with no immediate warning signs."
            )

        market_summary = " ".join(summary_parts)

        # Scale float probability to 0-100 integer for output consistency
        fb_prob_int = int(false_breakout_prob * 100)

        return {
            "ticker": ticker,
            "market_summary": market_summary,
            "confidence_interpretation": confidence_interpretation,
            "risk_assessment": risk_assessment,
            "overall_signal_quality": overall_signal_quality,
            "false_breakout_probability": fb_prob_int,
        }
