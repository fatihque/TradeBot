# ==============================================================================
# Course: Advanced Python
# Project: EMA Crossover Trading Bot
# Team Members: Bahadır Girginoğlu, Rauf Fatih Ay, Hüseyin Eren Pala , Hamza Koçak
# Team ID'S : 252010020013 , 252010020127 , 242010020006 , 242010020012

from AlgorithmImports import *

class StudentTradeBot(QCAlgorithm):
    
    def Initialize(self):
        # We set the start and end dates for our backtest
        self.SetStartDate(2023, 1, 1)
        self.SetEndDate(2024, 1, 1)
        self.SetCash(10000) # Starting capital
        
        # Adding EURUSD pair with hourly data
        self.pair = self.AddForex("EURUSD", Resolution.Hour).Symbol

        # Defining Exponential Moving Averages (EMA) for technical analysis
        self.ema_10 = self.EMA(self.pair, 10, Resolution.Hour)
        self.ema_50 = self.EMA(self.pair, 50, Resolution.Hour)
        
        # Risk limits
        self.stop_loss = 0.01  # 1% loss limit
        self.take_profit = 0.02 # 2% profit target

        # We need this to load historical data for EMAs before trading starts
        self.SetWarmUp(50)

    def OnData(self, data):
        # Check if indicators are ready and we have data
        if not self.ema_10.IsReady or not self.ema_50.IsReady:
            return
            
        if not data.ContainsKey(self.pair):
            return

        price = self.Securities[self.pair].Price

        # If we already have an open trade, check risk management and don't open new ones
        if self.Portfolio[self.pair].Invested:
            self.manage_risk()
            return 

        # BUY Logic: 10 EMA crosses above 50 EMA
        if self.ema_10.Current.Value > self.ema_50.Current.Value:
            self.SetHoldings(self.pair, 1.0)
            self.Debug(f"[{self.Time}] Bought EURUSD at {price}")
            
        # SELL Logic: 10 EMA crosses below 50 EMA
        elif self.ema_10.Current.Value < self.ema_50.Current.Value:
            self.SetHoldings(self.pair, -1.0)
            self.Debug(f"[{self.Time}] Sold EURUSD at {price}")

    def manage_risk(self):
        # Function to check profit and loss percentages
        profit_percent = self.Portfolio[self.pair].UnrealizedProfitPercent
        
        if profit_percent >= self.take_profit:
            self.Liquidate(self.pair)
            self.Debug(f"[{self.Time}] Take Profit. Gained: %{profit_percent*100:.2f}")
            
        elif profit_percent <= -self.stop_loss:
            self.Liquidate(self.pair)
            self.Debug(f"[{self.Time}] Stop Loss. Lost: %{profit_percent*100:.2f}")
