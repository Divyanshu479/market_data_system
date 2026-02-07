"""
Data Fetcher Module - Fetches market data from various sources
"""

import requests
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import logging
from typing import List, Dict
import time

logger = logging.getLogger(__name__)


class MarketDataFetcher:
    """Fetches market data from multiple sources"""
    
    def __init__(self, symbols: List[str]):
        self.symbols = symbols
        
    def fetch_yahoo_finance(self, symbol: str, period: str = '1mo') -> pd.DataFrame:
        """
        Fetch data from Yahoo Finance
        
        Args:
            symbol: Stock ticker symbol
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            
        Returns:
            DataFrame with market data
        """
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period)
            df['Symbol'] = symbol
            logger.info(f"Successfully fetched data for {symbol}")
            return df
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def fetch_multiple_symbols(self, period: str = '1mo') -> pd.DataFrame:
        """
        Fetch data for multiple symbols
        
        Args:
            period: Time period for historical data
            
        Returns:
            Combined DataFrame with all symbols
        """
        all_data = []
        for symbol in self.symbols:
            df = self.fetch_yahoo_finance(symbol, period)
            if not df.empty:
                all_data.append(df)
            time.sleep(0.5)  # Rate limiting
        
        if all_data:
            combined_df = pd.concat(all_data)
            combined_df.reset_index(inplace=True)
            return combined_df
        return pd.DataFrame()
    
    def fetch_current_prices(self) -> Dict[str, float]:
        """
        Fetch current prices for all symbols
        
        Returns:
            Dictionary with symbol: price pairs
        """
        prices = {}
        for symbol in self.symbols:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                prices[symbol] = info.get('currentPrice', info.get('regularMarketPrice', 0))
                logger.info(f"Current price for {symbol}: ${prices[symbol]:.2f}")
            except Exception as e:
                logger.error(f"Error fetching current price for {symbol}: {str(e)}")
                prices[symbol] = 0
            time.sleep(0.3)
        return prices
    
    def fetch_company_info(self, symbol: str) -> Dict:
        """
        Fetch company information
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Dictionary with company info
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            return {
                'symbol': symbol,
                'name': info.get('longName', 'N/A'),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'dividend_yield': info.get('dividendYield', 0),
                '52_week_high': info.get('fiftyTwoWeekHigh', 0),
                '52_week_low': info.get('fiftyTwoWeekLow', 0),
            }
        except Exception as e:
            logger.error(f"Error fetching company info for {symbol}: {str(e)}")
            return {}
    
    def calculate_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate various financial metrics
        
        Args:
            df: DataFrame with market data
            
        Returns:
            DataFrame with calculated metrics
        """
        if df.empty:
            return df
        
        # Group by symbol for calculations
        metrics_list = []
        
        for symbol in df['Symbol'].unique():
            symbol_data = df[df['Symbol'] == symbol].copy()
            symbol_data = symbol_data.sort_values('Date')
            
            if len(symbol_data) > 0:
                # Calculate returns
                symbol_data['Daily_Return'] = symbol_data['Close'].pct_change()
                symbol_data['Cumulative_Return'] = (1 + symbol_data['Daily_Return']).cumprod() - 1
                
                # Calculate moving averages
                symbol_data['MA_7'] = symbol_data['Close'].rolling(window=7).mean()
                symbol_data['MA_20'] = symbol_data['Close'].rolling(window=20).mean()
                
                # Calculate volatility (standard deviation of returns)
                symbol_data['Volatility'] = symbol_data['Daily_Return'].rolling(window=20).std()
                
                metrics_list.append(symbol_data)
        
        if metrics_list:
            return pd.concat(metrics_list)
        return pd.DataFrame()


class DataAggregator:
    """Aggregates and summarizes market data"""
    
    @staticmethod
    def create_summary(df: pd.DataFrame) -> pd.DataFrame:
        """
        Create summary statistics for each symbol
        
        Args:
            df: DataFrame with market data
            
        Returns:
            Summary DataFrame
        """
        if df.empty:
            return pd.DataFrame()
        
        summary_data = []
        
        for symbol in df['Symbol'].unique():
            symbol_data = df[df['Symbol'] == symbol]
            
            if len(symbol_data) > 0:
                first_price = symbol_data.iloc[0]['Close']
                last_price = symbol_data.iloc[-1]['Close']
                total_return = ((last_price - first_price) / first_price) * 100
                
                summary = {
                    'Symbol': symbol,
                    'Start_Price': first_price,
                    'End_Price': last_price,
                    'Total_Return_%': total_return,
                    'Max_Price': symbol_data['High'].max(),
                    'Min_Price': symbol_data['Low'].min(),
                    'Avg_Volume': symbol_data['Volume'].mean(),
                    'Volatility': symbol_data['Daily_Return'].std() if 'Daily_Return' in symbol_data.columns else 0
                }
                summary_data.append(summary)
        
        return pd.DataFrame(summary_data)
