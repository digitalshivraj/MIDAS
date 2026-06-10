import numpy as np
import pandas as pd
import pywt
from sklearn.mixture import GaussianMixture # Replaced hmmlearn for stability
from datetime import datetime, timedelta, timezone

class KalmanFilter:
    def __init__(self, Q=1e-5, R=1e-3):
        self.Q, self.R, self.P, self.x = Q, R, 1.0, None

    def update(self, measurement):
        measurement = float(measurement)
        if self.x is None: self.x = measurement
        P_pred = self.P + self.Q
        K = P_pred / (P_pred + self.R)
        self.x = self.x + K * (measurement - self.x)
        self.P = (1 - K) * P_pred
        return float(self.x)

class WaveletAnalyzer:
    def __init__(self, wavelet='db4', level=3):
        self.wavelet, self.level = wavelet, level

    def get_signal_strength(self, prices):
        data = np.array(prices, dtype=np.float64, copy=True)
        if len(data) < 128: return 0.5
        coeffs = pywt.wavedec(data, self.wavelet, level=self.level)
        energy = np.sum(np.square(coeffs[0]))
        noise = np.sum([np.sum(np.square(c)) for c in coeffs[1:]])
        return float(min(1.0, energy / (noise + 1e-8)))

class MarketRegimeGMM:
    """Replaced HMM with GMM to bypass C++ Compiler requirement"""
    def __init__(self, states=3):
        self.model = GaussianMixture(n_components=states, covariance_type="full", random_state=42)
        self.is_trained = False

    def train(self, prices):
        data = np.array(prices, dtype=np.float64)
        returns = np.diff(np.log(data + 1e-6)).reshape(-1, 1)
        returns = np.nan_to_num(returns, nan=0.0)
        try:
            self.model.fit(returns)
            self.is_trained = True
        except:
            self.is_trained = False

class HurstExponent:
    def compute(self, prices):
        data = np.array(prices, dtype=np.float64)
        lags = range(2, 20)
        tau = [np.sqrt(np.std(np.subtract(data[lag:], data[:-lag]))) for lag in lags]
        h = np.polyfit(np.log(lags), np.log(tau), 1)[0] * 2.0
        return float(np.clip(h, 0, 1))

class OrderFlow:
    def analyze(self, df):
        buy_vol = float(df[df['close'] > df['open']]['tick_volume'].sum())
        sell_vol = float(df[df['close'] < df['open']]['tick_volume'].sum())
        total = buy_vol + sell_vol
        return float(abs((buy_vol - sell_vol) / total)) if total > 0 else 0.5

class EnsembleScorer:
    def __init__(self):
        self.weights = {"gmm": 0.20, "kalman": 0.30, "orderflow": 0.25, "wavelet": 0.15, "hurst": 0.10}

    def calculate_confidence(self, gmm_p, k_p, f_p, w_p, h_p):
        score = (gmm_p * self.weights["gmm"]) + (k_p * self.weights["kalman"]) + \
                (f_p * self.weights["orderflow"]) + (w_p * self.weights["wavelet"]) + \
                (h_p * self.weights["hurst"])
        return float(score * 100)

class NewsFilter:
    def __init__(self, pause_window=30):
        self.pause_window = pause_window
        self.high_impact_events = [] 

    def is_market_safe(self):
        now = datetime.now(timezone.utc)
        for event_time in self.high_impact_events:
            if (event_time - timedelta(minutes=self.pause_window)) <= now <= (event_time + timedelta(minutes=self.pause_window)):
                return False
        return True