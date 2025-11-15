"""
Autonomous Quantum AI Trading Bot
==================================

Real market data integration with Drift Protocol.
Priority 2: Real Market Data Integration
"""

import asyncio
import logging
import os
import sys
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import random
import json

# Optional imports with fallbacks
try:
    import pandas as pd
    import numpy as np
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("Warning: pandas/numpy not available - using basic data structures")

try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False
    print("Warning: TA-Lib not available - using basic technical analysis")

try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn not available - using basic ML")

# Local imports
from core.ai_decider import AIDecider
from core.drift_gateway import get_drift_client, connect as drift_connect

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AutonomousQuantumAI:
    """
    Main autonomous trading bot class.
    Implements real market data integration (Priority 2).
    """

    def __init__(self):
        """Initialize the trading bot."""
        self.ai_decider = AIDecider()
        self.drift_client = None
        self.is_running = False
        self.markets = [
            'SOL-PERP', 'BTC-PERP', 'ETH-PERP', 'JTO-PERP',
            'TAO-PERP', 'ZEC-PERP', 'WIF-PERP', 'DRIFT-PERP', 'ICP-PERP'
        ]
        self.scan_interval = 90  # seconds
        self.risk_per_trade = 0.02  # 2% risk per trade
        self.max_positions = 3

        # Load environment variables
        self.load_environment()

        print("Autonomous Quantum AI Trading Bot initialized")
        print(f"Markets: {len(self.markets)} perpetual futures")
        print(f"Scan interval: {self.scan_interval} seconds")

    def load_environment(self):
        """Load environment variables from .runtime.env file."""
        env_file = '.runtime.env'
        if os.path.exists(env_file):
            try:
                with open(env_file, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            key, value = line.split('=', 1)
                            os.environ[key.strip()] = value.strip()
                print("Environment variables loaded")
            except Exception as e:
                print(f"Error loading environment: {e}")
        else:
            print("No .runtime.env file found - using defaults")

    async def initialize(self) -> bool:
        """
        Initialize all components.
        Returns True if successful, False otherwise.
        """
        try:
            # Connect to Drift Protocol
            print("Connecting to Drift Protocol...")
            self.drift_client = await get_drift_client()

            if self.drift_client:
                print("Connected to Drift Protocol - REAL MARKET DATA ENABLED")
            else:
                print("Drift connection failed - using fallback data")

            # Initialize AI decider
            await self.ai_decider.initialize()
            print("AI Decision Engine initialized")

            return True

        except Exception as e:
            logger.error(f"Initialization failed: {e}")
            return False

    async def get_real_market_data(self, symbol: str) -> Optional[Dict]:
        """
        Get real market data from Drift Protocol.
        Priority 2 implementation.

        Returns market data dictionary or None if unavailable.
        """
        if self.drift_client:
            try:
                data = await self.drift_client.get_market_data(symbol)
                if data:
                    data['source'] = 'drift_real'
                    print(f"REAL market data for {symbol}: ${data.get('current_price', 'N/A'):.2f}")
                    return data
            except Exception as e:
                logger.error(f"Error getting real market data for {symbol}: {e}")

        # Fallback to simulated data
        return await self.get_fallback_market_data(symbol)

    async def get_fallback_market_data(self, symbol: str) -> Dict:
        """
        Generate fallback market data when real data is unavailable.
        Used for testing and when Drift is down.
        """
        # This is implemented in drift_gateway.py
        if self.drift_client:
            return self.drift_client._get_simulated_market_data(symbol)

        # Basic fallback if no client
        base_prices = {
            'SOL-PERP': 180.0, 'BTC-PERP': 95000.0, 'ETH-PERP': 3800.0,
            'JTO-PERP': 4.20, 'TAO-PERP': 850.0, 'ZEC-PERP': 45.0,
            'WIF-PERP': 3.80, 'DRIFT-PERP': 0.85, 'ICP-PERP': 12.50
        }

        price = base_prices.get(symbol, 100.0) * (1 + random.uniform(-0.02, 0.02))

        return {
            'symbol': symbol,
            'current_price': price,
            'volume': random.uniform(100000, 10000000),
            'volatility': random.uniform(0.01, 0.05),
            'source': 'fallback'
        }

    async def generate_market_analysis(self, symbol: str) -> Dict:
        """
        Generate comprehensive market analysis using real data.
        Priority 2: Uses actual market data instead of random simulation.

        Returns analysis dictionary with trading signals.
        """
        # Get real market data (Priority 2)
        market_data = await self.get_real_market_data(symbol)

        if not market_data:
            return {'error': 'No market data available'}

        # Extract real data points
        current_price = market_data.get('current_price', 0)
        volume = market_data.get('volume', 0)
        volatility = market_data.get('volatility', 0.02)
        prices = market_data.get('prices', [current_price] * 24)

        # Technical analysis
        analysis = {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'current_price': current_price,
            'volume': volume,
            'volatility': volatility,
            'source': market_data.get('source', 'unknown')
        }

        # Price momentum (real calculation)
        if len(prices) >= 2:
            short_term_change = (prices[-1] - prices[-2]) / prices[-2]
            long_term_change = (prices[-1] - prices[0]) / prices[0] if len(prices) >= 24 else 0

            analysis.update({
                'momentum_short': short_term_change,
                'momentum_long': long_term_change,
                'trend_strength': abs(long_term_change)
            })

        # Volume analysis
        avg_volume = market_data.get('avg_volume', volume)
        volume_ratio = volume / avg_volume if avg_volume > 0 else 1.0

        analysis.update({
            'volume_ratio': volume_ratio,
            'volume_signal': 'high' if volume_ratio > 1.5 else 'normal'
        })

        # Volatility assessment
        analysis.update({
            'volatility_level': 'high' if volatility > 0.03 else 'normal',
            'risk_adjusted': volatility * self.risk_per_trade
        })

        # Generate AI-powered decision
        ai_decision = await self.ai_decider.decide(analysis)

        analysis.update({
            'ai_decision': ai_decision,
            'confidence': ai_decision.get('confidence', 0),
            'action': ai_decision.get('action', 'hold'),
            'position_size': ai_decision.get('position_size', 0)
        })

        return analysis

    async def execute_trade(self, symbol: str, action: str, size: float) -> bool:
        """
        Execute a trade on Drift Protocol.

        Args:
            symbol: Trading pair
            action: 'buy' or 'sell'
            size: Position size

        Returns:
            True if successful, False otherwise
        """
        if not self.drift_client:
            print(f"SIMULATION: Would {action} {size} {symbol}")
            return True

        try:
            success = await self.drift_client.place_order(symbol, action, size)
            if success:
                print(f"Executed {action} order: {size} {symbol}")
            else:
                print(f"Failed to execute {action} order: {size} {symbol}")
            return success

        except Exception as e:
            logger.error(f"Trade execution failed: {e}")
            return False

    async def scan_markets(self) -> List[Dict]:
        """
        Scan all markets and generate analysis.
        Returns list of market analyses.
        """
        analyses = []

        for symbol in self.markets:
            try:
                analysis = await self.generate_market_analysis(symbol)
                analyses.append(analysis)

                # Log key insights
                action = analysis.get('action', 'hold')
                confidence = analysis.get('confidence', 0)
                price = analysis.get('current_price', 0)

                print(f"{symbol}: ${price:.2f} | Action: {action} | Confidence: {confidence:.2f}")

            except Exception as e:
                logger.error(f"Error analyzing {symbol}: {e}")
                analyses.append({'symbol': symbol, 'error': str(e)})

        return analyses

    async def run_autonomous_cycle(self):
        """
        Run one complete autonomous trading cycle.
        Scans markets, makes decisions, executes trades.
        """
        print(f"Starting autonomous trading cycle at {datetime.now()}")

        # Scan all markets
        analyses = await self.scan_markets()

        # Filter for actionable trades
        actionable_trades = [
            analysis for analysis in analyses
            if analysis.get('action') in ['buy', 'sell'] and
               analysis.get('confidence', 0) > 0.6  # Minimum confidence threshold
        ]

        if not actionable_trades:
            print("No actionable trades found this cycle")
            return

        # Sort by confidence and limit to max positions
        actionable_trades.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        actionable_trades = actionable_trades[:self.max_positions]

        # Execute trades
        for trade in actionable_trades:
            symbol = trade['symbol']
            action = trade['action']
            size = trade.get('position_size', 0.1)  # Default small size

            if size > 0:
                await self.execute_trade(symbol, action, size)

        print(f"Completed cycle with {len(actionable_trades)} trades")

    async def run_autonomous_mode(self):
        """
        Run the bot in autonomous trading mode.
        Continuously scans markets and executes trades.
        """
        print("Starting autonomous trading mode...")
        print("This will execute REAL trades on Drift Protocol")
        print("Press Ctrl+C to stop")

        self.is_running = True

        try:
            while self.is_running:
                await self.run_autonomous_cycle()

                # Wait for next scan
                await asyncio.sleep(self.scan_interval)

        except KeyboardInterrupt:
            print("Autonomous mode stopped by user")
        except Exception as e:
            logger.error(f"Autonomous mode error: {e}")
        finally:
            self.is_running = False

    async def run_test_mode(self):
        """
        Run in test mode - analyzes markets without executing trades.
        Used for validating Priority 2 real market data integration.
        """
        print("Running test mode - analyzing markets without trading")

        # Run a few test cycles
        for i in range(3):
            print(f"Test Cycle {i+1}")
            analyses = await self.scan_markets()

            # Check if using real data
            real_data_count = sum(1 for a in analyses if a.get('source') == 'drift_real')
            print(f"Real market data sources: {real_data_count}/{len(analyses)}")

            await asyncio.sleep(5)  # Brief pause between cycles

        print("Test mode completed")

    async def cleanup(self):
        """Clean up resources."""
        if self.drift_client:
            await self.drift_client.disconnect()

        print("Cleanup completed")


async def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Autonomous Quantum AI Trading Bot')
    parser.add_argument('--test', action='store_true', help='Run in test mode (no real trades)')
    parser.add_argument('--test-market-data', action='store_true', help='Test market data integration only')

    args = parser.parse_args()

    # Create and initialize bot
    bot = AutonomousQuantumAI()

    try:
        success = await bot.initialize()
        if not success:
            print("Bot initialization failed")
            return

        if args.test_market_data:
            # Test Priority 2: Real Market Data Integration
            print("Testing Priority 2: Real Market Data Integration")

            for symbol in ['SOL-PERP', 'BTC-PERP']:
                data = await bot.get_real_market_data(symbol)
                if data:
                    source = data.get('source', 'unknown')
                    price = data.get('current_price', 'N/A')
                    print(f"{symbol}: {source} data - Price: ${price}")
                else:
                    print(f"{symbol}: No data available")

            print("Priority 2 validation completed")

        elif args.test:
            await bot.run_test_mode()
        else:
            await bot.run_autonomous_mode()

    except KeyboardInterrupt:
        print("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot error: {e}")
    finally:
        await bot.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
