# M.I.D.A.S. (Mathematical Intelligence for Dynamic Automated Scalping)

An institutional-grade autonomous trading system for XAUUSD (Gold Spot), utilizing Digital Signal Processing and Machine Learning to execute high-precision trades.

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
- **v3.4 Institutional Hub**: Live/Active
- **Execution**: MetaTrader 5 (IC Markets SC-Demo)
- **Status**: Stable, High-Frequency Scalping Node