# M.I.D.A.S. (Mathematical Intelligence for Dynamic Automated Scalping)

A research trading system for XAUUSD (Gold Spot) that uses Digital Signal Processing and Machine Learning to filter and size trades.

## Architecture
- **Layer 1**: DSP (Kalman Filter + Wavelet DWT) for noise reduction.
- **Layer 2**: Market Context (HMM Regime Detection + Hurst Exponent).
- **Layer 3**: Ensemble Scorer (Weighted confidence voting).
- **Layer 4**: XGBoost Gatekeeper (Self-learning probability).
- **Layer 5**: Kelly Criterion (Dynamic position sizing).

## Tech Stack
- **Engine**: Python 3.9+
- **Broker API**: MetaTrader 5 (Native C++ Bridge)
- **Math Core**: NumPy, Scipy, Pandas, PyWavelets, Scikit-learn, XGBoost

## Project Status
- **Closed research.** MIDAS was the first phase of a three-phase research program on XAUUSD (MIDAS, APEX, ARIA).
- Walk-forward backtests with realistic trading costs showed no tradable edge, so the program was closed. The full write-up is on [my profile](https://github.com/digitalshivraj).
- The bot ran on a MetaTrader 5 demo account only.

## Running it
Set the MetaTrader 5 account in environment variables before starting the bot:

```
MT5_LOGIN=<account number>
MT5_PASSWORD=<account password>
MT5_SERVER=<broker server name>
```
