"""
AI Decision Engine
==================

Multi-model AI fusion for trading decisions.
Priority 3: Enhanced AI Capabilities
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import random
import json

logger = logging.getLogger(__name__)

# Optional ML imports
try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class TechnicalModel:
    """Technical analysis model for price action and indicators."""

    def __init__(self):
        self.name = "technical"
        self.weight = 0.3
        self.performance_history = []

    async def analyze(self, market_data: Dict) -> Dict:
        """
        Perform technical analysis on market data.

        Returns analysis with signal and confidence.
        """
        try:
            price = market_data.get('current_price', 0)
            momentum_short = market_data.get('momentum_short', 0)
            momentum_long = market_data.get('momentum_long', 0)
            volume_ratio = market_data.get('volume_ratio', 1.0)
            volatility = market_data.get('volatility', 0.02)

            # Technical signals
            signals = []

            # Momentum signals
            if momentum_short > 0.01:
                signals.append(('bullish', 0.7))
            elif momentum_short < -0.01:
                signals.append(('bearish', 0.7))

            # Volume confirmation
            if volume_ratio > 1.5 and momentum_short > 0:
                signals.append(('bullish_volume', 0.8))
            elif volume_ratio > 1.5 and momentum_short < 0:
                signals.append(('bearish_volume', 0.8))

            # Volatility filter
            if volatility > 0.05:
                risk_penalty = 0.2
            else:
                risk_penalty = 0

            # Combine signals
            if not signals:
                return {'signal': 'neutral', 'confidence': 0.5, 'weight': self.weight}

            # Weighted average of signals
            bullish_weight = sum(conf for sig, conf in signals if sig.startswith('bullish'))
            bearish_weight = sum(conf for sig, conf in signals if sig.startswith('bearish'))

            if bullish_weight > bearish_weight:
                signal = 'buy'
                confidence = min(bullish_weight / len(signals), 1.0) - risk_penalty
            elif bearish_weight > bullish_weight:
                signal = 'sell'
                confidence = min(bearish_weight / len(signals), 1.0) - risk_penalty
            else:
                signal = 'hold'
                confidence = 0.5

            return {
                'signal': signal,
                'confidence': max(0.1, confidence),
                'weight': self.weight,
                'signals': signals
            }

        except Exception as e:
            logger.error(f"Technical analysis error: {e}")
            return {'signal': 'neutral', 'confidence': 0.1, 'weight': self.weight}


class SentimentModel:
    """Sentiment analysis model for market psychology."""

    def __init__(self):
        self.name = "sentiment"
        self.weight = 0.2
        self.performance_history = []

    async def analyze(self, market_data: Dict) -> Dict:
        """
        Analyze market sentiment from price action and volume.

        Returns sentiment-based signal.
        """
        try:
            volatility = market_data.get('volatility', 0.02)
            volume_ratio = market_data.get('volume_ratio', 1.0)
            trend_strength = market_data.get('trend_strength', 0)

            # Sentiment indicators
            sentiment_score = 0.5  # Neutral baseline

            # High volatility often indicates fear/uncertainty
            if volatility > 0.04:
                sentiment_score -= 0.2
            elif volatility < 0.01:
                sentiment_score += 0.1  # Low volatility = confidence

            # High volume with trend = conviction
            if volume_ratio > 2.0 and trend_strength > 0.05:
                sentiment_score += 0.3
            elif volume_ratio > 2.0 and trend_strength < -0.05:
                sentiment_score -= 0.3

            # Convert to signal
            if sentiment_score > 0.7:
                signal, confidence = 'buy', min(sentiment_score, 1.0)
            elif sentiment_score < 0.3:
                signal, confidence = 'sell', min(1 - sentiment_score, 1.0)
            else:
                signal, confidence = 'hold', 0.5

            return {
                'signal': signal,
                'confidence': confidence,
                'weight': self.weight,
                'sentiment_score': sentiment_score
            }

        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return {'signal': 'neutral', 'confidence': 0.1, 'weight': self.weight}


class RiskModel:
    """Risk assessment model for position sizing and risk management."""

    def __init__(self):
        self.name = "risk"
        self.weight = 0.25
        self.performance_history = []

    async def analyze(self, market_data: Dict) -> Dict:
        """
        Assess risk levels and provide risk-adjusted signals.

        Returns risk assessment with position sizing.
        """
        try:
            volatility = market_data.get('volatility', 0.02)
            volume_ratio = market_data.get('volume_ratio', 1.0)
            current_price = market_data.get('current_price', 0)

            # Risk assessment
            risk_score = 0.5  # Baseline

            # Volatility risk
            if volatility > 0.05:
                risk_score += 0.3  # High risk
            elif volatility < 0.01:
                risk_score -= 0.2  # Low risk

            # Volume risk (low volume = higher risk)
            if volume_ratio < 0.5:
                risk_score += 0.2
            elif volume_ratio > 2.0:
                risk_score -= 0.1

            # Determine position size based on risk
            if risk_score > 0.8:
                signal, confidence, position_size = 'hold', 0.8, 0  # Too risky
            elif risk_score > 0.6:
                signal, confidence, position_size = 'hold', 0.6, 0  # High risk, reduce size
            elif risk_score < 0.3:
                signal, confidence, position_size = 'aggressive', 0.8, 0.05  # Low risk, larger size
            else:
                signal, confidence, position_size = 'normal', 0.6, 0.02  # Normal risk

            return {
                'signal': signal,
                'confidence': confidence,
                'weight': self.weight,
                'risk_score': risk_score,
                'position_size': position_size,
                'max_loss': position_size * current_price * 0.02  # 2% max loss
            }

        except Exception as e:
            logger.error(f"Risk analysis error: {e}")
            return {'signal': 'neutral', 'confidence': 0.1, 'weight': self.weight}


class MomentumModel:
    """Momentum analysis model for trend following."""

    def __init__(self):
        self.name = "momentum"
        self.weight = 0.25
        self.performance_history = []

    async def analyze(self, market_data: Dict) -> Dict:
        """
        Analyze momentum and trend strength.

        Returns momentum-based signal.
        """
        try:
            momentum_short = market_data.get('momentum_short', 0)
            momentum_long = market_data.get('momentum_long', 0)
            trend_strength = market_data.get('trend_strength', 0)

            # Momentum signals
            momentum_score = 0.5

            # Short-term momentum
            if momentum_short > 0.02:
                momentum_score += 0.4
            elif momentum_short < -0.02:
                momentum_score -= 0.4

            # Long-term trend confirmation
            if momentum_long > 0.05 and momentum_short > 0:
                momentum_score += 0.2  # Strong uptrend
            elif momentum_long < -0.05 and momentum_short < 0:
                momentum_score -= 0.2  # Strong downtrend

            # Trend strength filter
            if trend_strength > 0.1:
                momentum_score *= 1.2  # Strengthen signal
            elif trend_strength < 0.02:
                momentum_score *= 0.8  # Weaken signal

            # Convert to signal
            if momentum_score > 0.7:
                signal, confidence = 'buy', min(momentum_score, 1.0)
            elif momentum_score < 0.3:
                signal, confidence = 'sell', min(1 - momentum_score, 1.0)
            else:
                signal, confidence = 'hold', 0.5

            return {
                'signal': signal,
                'confidence': confidence,
                'weight': self.weight,
                'momentum_score': momentum_score,
                'trend_strength': trend_strength
            }

        except Exception as e:
            logger.error(f"Momentum analysis error: {e}")
            return {'signal': 'neutral', 'confidence': 0.1, 'weight': self.weight}


class AIDecider:
    """
    Main AI decision engine with multi-model fusion.
    Combines multiple AI models for robust trading decisions.
    """

    def __init__(self):
        """Initialize the AI decision engine."""
        self.models = {
            'technical': TechnicalModel(),
            'sentiment': SentimentModel(),
            'risk': RiskModel(),
            'momentum': MomentumModel()
        }
        self.decision_history = []
        self.performance_tracking = True

        print("AI Decision Engine initialized with 4 models")

    async def initialize(self):
        """Initialize all AI models."""
        print("Initializing AI models...")

        # Initialize each model
        for name, model in self.models.items():
            try:
                # Model-specific initialization if needed
                print(f"{name} model ready")
            except Exception as e:
                logger.error(f"Failed to initialize {name} model: {e}")

        print("All AI models initialized")

    async def decide(self, market_data: Dict) -> Dict:
        """
        Make a trading decision using multi-model fusion.

        Args:
            market_data: Market analysis data

        Returns:
            Decision dictionary with action, confidence, and position size
        """
        try:
            # Get predictions from all models
            model_predictions = {}
            for name, model in self.models.items():
                prediction = await model.analyze(market_data)
                model_predictions[name] = prediction

            # Fuse decisions using weighted voting
            fused_decision = await self._fuse_decisions(model_predictions)

            # Adjust weights based on performance (if enabled)
            if self.performance_tracking:
                await self._update_model_weights(model_predictions, fused_decision)

            # Store decision for analysis
            decision_record = {
                'timestamp': datetime.now().isoformat(),
                'symbol': market_data.get('symbol'),
                'model_predictions': model_predictions,
                'fused_decision': fused_decision,
                'market_data': market_data
            }
            self.decision_history.append(decision_record)

            return fused_decision

        except Exception as e:
            logger.error(f"Decision fusion error: {e}")
            return {
                'action': 'hold',
                'confidence': 0.1,
                'position_size': 0,
                'reason': f'Error: {str(e)}'
            }

    async def _fuse_decisions(self, model_predictions: Dict) -> Dict:
        """
        Fuse multiple model predictions into a single decision.

        Uses weighted voting with confidence scores.
        """
        # Collect votes by action
        votes = {'buy': [], 'sell': [], 'hold': []}

        for model_name, prediction in model_predictions.items():
            signal = prediction.get('signal', 'hold')
            confidence = prediction.get('confidence', 0)
            weight = prediction.get('weight', 0.25)

            # Weighted confidence
            weighted_confidence = confidence * weight
            votes[signal].append(weighted_confidence)

        # Calculate weighted averages
        buy_strength = sum(votes['buy']) / len(votes['buy']) if votes['buy'] else 0
        sell_strength = sum(votes['sell']) / len(votes['sell']) if votes['sell'] else 0
        hold_strength = sum(votes['hold']) / len(votes['hold']) if votes['hold'] else 0

        # Determine action
        strengths = [('buy', buy_strength), ('sell', sell_strength), ('hold', hold_strength)]
        action, confidence = max(strengths, key=lambda x: x[1])

        # Risk-adjusted position sizing
        risk_model = model_predictions.get('risk', {})
        base_position_size = risk_model.get('position_size', 0.02)

        # Adjust position size based on confidence
        if confidence > 0.8:
            position_size = base_position_size * 1.5  # Increase for high confidence
        elif confidence > 0.6:
            position_size = base_position_size
        else:
            position_size = base_position_size * 0.5  # Reduce for low confidence

        # Minimum position size threshold
        if confidence < 0.4:
            action = 'hold'
            position_size = 0

        return {
            'action': action,
            'confidence': confidence,
            'position_size': position_size,
            'model_weights': {name: pred.get('weight', 0) for name, pred in model_predictions.items()},
            'vote_breakdown': {
                'buy': buy_strength,
                'sell': sell_strength,
                'hold': hold_strength
            }
        }

    async def _update_model_weights(self, model_predictions: Dict, fused_decision: Dict):
        """
        Update model weights based on recent performance.
        Implements dynamic weight adjustment for better fusion.
        """
        # This is a simplified implementation
        # In production, this would use more sophisticated performance tracking

        for model_name, prediction in model_predictions.items():
            model = self.models[model_name]

            # Simple performance heuristic: reward models that agree with final decision
            model_signal = prediction.get('signal', 'hold')
            final_action = fused_decision.get('action', 'hold')

            if model_signal == final_action:
                # Small reward for agreement
                model.weight = min(0.4, model.weight * 1.01)
            else:
                # Small penalty for disagreement
                model.weight = max(0.1, model.weight * 0.99)

    def get_model_performance(self) -> Dict:
        """Get performance statistics for all models."""
        return {
            name: {
                'weight': model.weight,
                'performance_history': len(model.performance_history)
            }
            for name, model in self.models.items()
        }

    def reset_weights(self):
        """Reset all model weights to default values."""
        default_weights = {
            'technical': 0.3,
            'sentiment': 0.2,
            'risk': 0.25,
            'momentum': 0.25
        }

        for name, weight in default_weights.items():
            if name in self.models:
                self.models[name].weight = weight

        print("Model weights reset to defaults")
