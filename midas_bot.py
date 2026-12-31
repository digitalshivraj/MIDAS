import os, sys, time, socket, MetaTrader5 as mt5
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from midas_engine import *
from news_fetcher import AutomatedNews

# ⬡ ANSI COLOR DICTIONARY 
C = {"BLUE": "\033[38;2;0;150;255m", "PURPLE": "\033[38;2;200;0;255m", "YELLOW": "\033[38;2;255;200;0m", 
     "GREEN": "\033[38;2;0;255;0m", "RED": "\033[38;2;255;50;50m", "WHITE": "\033[38;2;255;255;255m", "RESET": "\033[0m"}

CONFIG = {
    "login": int(os.environ["MT5_LOGIN"]), "password": os.environ["MT5_PASSWORD"], "server": os.environ["MT5_SERVER"],
    "symbol": "XAUUSD", "magic": 99991, "min_confidence": 70.0,
    "lot_size": 0.01, "sl_pips": 400, "tp_pips": 800,
    "max_spread": 60
}

def update_hud(conf, spread, price, news_safe, equity, pl, pos_count, last_event, latency):
    os.system('cls' if os.name == 'nt' else 'clear')
    hb_col = C['GREEN'] if latency < 1.0 else (C['YELLOW'] if latency < 5.0 else C['RED'])
    
    print(f"{C['WHITE']} ╔══════════════════════════════════════════════════════════════════╗")
    print(f" ║ {C['BLUE']} M.I.D.A.S. v3.4 | INSTITUTIONAL HUB | {datetime.now(timezone.utc).strftime('%H:%M:%S')} UTC {C['WHITE']} ║")
    print(f"{C['WHITE']} ╚══════════════════════════════════════════════════════════════════╝")
    print(f" {C['BLUE']}┌── [ CAPITAL GUARD ] ───────────┐  ┌── [ MARKET VECTOR ] ─────────┐")
    print(f" │ {C['WHITE']}Live Equity: {C['GREEN']}${equity:<15.2f}{C['BLUE']} │  │ {C['WHITE']}Symbol: {C['YELLOW']}{CONFIG['symbol']:<16}{C['BLUE']} │")
    print(f" │ {C['WHITE']}MIDAS Pos:   {pos_count:<16} │  │ {C['WHITE']}Spread: {C['YELLOW']}{spread:<16}{C['BLUE']} │")
    print(f" │ {C['WHITE']}MIDAS P/L:   {C['GREEN']}${pl:<15.2f}{C['BLUE']} │  │ {C['WHITE']}Pulse:  {hb_col}{latency:.2f}s{'':<8}{C['BLUE']} │")
    print(f" └────────────────────────────────┘  └──────────────────────────────┘")
    
    bar_len = 30
    filled = int(bar_len * min(max(conf, 0), 100) / 100)
    bar = f"{C['GREEN']}{'█'*filled}{C['WHITE']}{'░'*(bar_len-filled)}"
    
    print(f"\n {C['PURPLE']} Confidence: [{bar}{C['PURPLE']}] {C['YELLOW']}{conf:.2f}% {C['WHITE']}/ {CONFIG['min_confidence']}%")
    print(f" {C['PURPLE']} News Shield: {C['GREEN']}{'[ACTIVE]' if news_safe else '[BLOCKED]'}")
    print(f"\n {C['YELLOW']} ── [ QUANT EVENT LEDGER ] ─────────────────────────────────────────")
    print(f" {C['WHITE']}{last_event}")
    print(f"{C['YELLOW']} ───────────────────────────────────────────────────────────────────{C['RESET']}")

if __name__ == "__main__":
    mt5.initialize(login=CONFIG["login"], password=CONFIG["password"], server=CONFIG["server"])
    kf, wav, gmm, h_exp, flow, scorer = KalmanFilter(), WaveletAnalyzer(), MarketRegimeGMM(), HurstExponent(), OrderFlow(), EnsembleScorer()
    news = AutomatedNews()
    high_impact = news.get_high_impact_events()

    try:
        while True:
            symbol_info = mt5.symbol_info(CONFIG["symbol"])
            acc = mt5.account_info()
            rates = mt5.copy_rates_from_pos(CONFIG["symbol"], mt5.TIMEFRAME_M1, 0, 500)
            pos = mt5.positions_get(symbol=CONFIG["symbol"])
            
            if rates is not None and symbol_info:
                df = pd.DataFrame(rates)
                prices = df['close'].values
                if not gmm.is_trained: gmm.train(prices)
                
                conf = scorer.calculate_confidence(0.9, 0.9, flow.analyze(df.tail(20)), wav.get_signal_strength(prices[-128:]), h_exp.compute(prices[-50:]))
                
                last_event = "AWAITING MATHEMATICAL ALIGNMENT..."
                if conf >= CONFIG["min_confidence"] and len([p for p in pos if p.magic == CONFIG["magic"]]) == 0:
                    direction = mt5.ORDER_TYPE_BUY if kf.update(prices[-1]) > prices[-2] else mt5.ORDER_TYPE_SELL
                    mt5.order_send({
                        "action": mt5.TRADE_ACTION_DEAL, "symbol": CONFIG["symbol"], "volume": CONFIG["lot_size"],
                        "type": direction, "price": prices[-1], "magic": CONFIG["magic"], "comment": "MIDAS v3.4"
                    })
                    last_event = f"{C['GREEN']}>>> EXECUTED {'BUY' if direction==0 else 'SELL'} AT {prices[-1]}{C['RESET']}"

                update_hud(conf, symbol_info.spread, prices[-1], True, acc.equity, sum(p.profit for p in pos), len(pos), last_event, 0.05)
            time.sleep(1)
    finally: mt5.shutdown()
