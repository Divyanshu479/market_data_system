"""
Visualization Module - Creates charts and graphs
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from typing import List, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['figure.dpi'] = 100


class MarketVisualizer:
    """Creates visualizations for market data"""
    
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
    
    def plot_price_history(self, df: pd.DataFrame, symbols: Optional[List[str]] = None, 
                           save_path: Optional[str] = None) -> str:
        """
        Plot price history for symbols
        
        Args:
            df: DataFrame with market data
            symbols: List of symbols to plot
            save_path: Path to save the figure
            
        Returns:
            Path to saved figure
        """
        if df.empty:
            logger.warning("No data to plot")
            return ""
        
        if symbols is None:
            symbols = df['Symbol'].unique()
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        for symbol in symbols:
            symbol_data = df[df['Symbol'] == symbol]
            if not symbol_data.empty:
                ax.plot(symbol_data['Date'], symbol_data['Close'], 
                       label=symbol, linewidth=2, marker='o', markersize=3)
        
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel('Close Price ($)', fontsize=12, fontweight='bold')
        ax.set_title('Stock Price History', fontsize=14, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path is None:
            save_path = f"{self.output_dir}/price_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        plt.savefig(save_path, bbox_inches='tight')
        plt.close()
        logger.info(f"Price history chart saved to {save_path}")
        
        return save_path
    
    def plot_returns_comparison(self, df: pd.DataFrame, save_path: Optional[str] = None) -> str:
        """
        Plot cumulative returns comparison
        
        Args:
            df: DataFrame with market data including returns
            save_path: Path to save the figure
            
        Returns:
            Path to saved figure
        """
        if df.empty or 'Cumulative_Return' not in df.columns:
            logger.warning("No returns data to plot")
            return ""
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        for symbol in df['Symbol'].unique():
            symbol_data = df[df['Symbol'] == symbol]
            if not symbol_data.empty:
                ax.plot(symbol_data['Date'], symbol_data['Cumulative_Return'] * 100,
                       label=symbol, linewidth=2)
        
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel('Cumulative Return (%)', fontsize=12, fontweight='bold')
        ax.set_title('Cumulative Returns Comparison', fontsize=14, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.axhline(y=0, color='black', linestyle='--', linewidth=1)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path is None:
            save_path = f"{self.output_dir}/returns_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        plt.savefig(save_path, bbox_inches='tight')
        plt.close()
        logger.info(f"Returns comparison chart saved to {save_path}")
        
        return save_path
    
    def plot_volume_analysis(self, df: pd.DataFrame, save_path: Optional[str] = None) -> str:
        """
        Plot trading volume analysis
        
        Args:
            df: DataFrame with market data
            save_path: Path to save the figure
            
        Returns:
            Path to saved figure
        """
        if df.empty:
            logger.warning("No data to plot")
            return ""
        
        symbols = df['Symbol'].unique()
        n_symbols = len(symbols)
        
        fig, axes = plt.subplots(n_symbols, 1, figsize=(14, 4*n_symbols))
        
        if n_symbols == 1:
            axes = [axes]
        
        for idx, symbol in enumerate(symbols):
            symbol_data = df[df['Symbol'] == symbol]
            if not symbol_data.empty:
                axes[idx].bar(symbol_data['Date'], symbol_data['Volume'], 
                            color='steelblue', alpha=0.7)
                axes[idx].set_title(f'{symbol} Trading Volume', fontsize=12, fontweight='bold')
                axes[idx].set_ylabel('Volume', fontsize=10)
                axes[idx].grid(True, alpha=0.3)
                plt.setp(axes[idx].xaxis.get_majorticklabels(), rotation=45)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = f"{self.output_dir}/volume_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        plt.savefig(save_path, bbox_inches='tight')
        plt.close()
        logger.info(f"Volume analysis chart saved to {save_path}")
        
        return save_path
    
    def plot_moving_averages(self, df: pd.DataFrame, symbol: str, 
                            save_path: Optional[str] = None) -> str:
        """
        Plot price with moving averages
        
        Args:
            df: DataFrame with market data
            symbol: Stock symbol
            save_path: Path to save the figure
            
        Returns:
            Path to saved figure
        """
        symbol_data = df[df['Symbol'] == symbol]
        
        if symbol_data.empty:
            logger.warning(f"No data for {symbol}")
            return ""
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        ax.plot(symbol_data['Date'], symbol_data['Close'], 
               label='Close Price', linewidth=2, color='blue')
        
        if 'MA_7' in symbol_data.columns:
            ax.plot(symbol_data['Date'], symbol_data['MA_7'], 
                   label='7-Day MA', linewidth=2, linestyle='--', color='orange')
        
        if 'MA_20' in symbol_data.columns:
            ax.plot(symbol_data['Date'], symbol_data['MA_20'], 
                   label='20-Day MA', linewidth=2, linestyle='--', color='green')
        
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel('Price ($)', fontsize=12, fontweight='bold')
        ax.set_title(f'{symbol} Price with Moving Averages', fontsize=14, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path is None:
            save_path = f"{self.output_dir}/ma_{symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        plt.savefig(save_path, bbox_inches='tight')
        plt.close()
        logger.info(f"Moving averages chart saved to {save_path}")
        
        return save_path
    
    def plot_volatility(self, df: pd.DataFrame, save_path: Optional[str] = None) -> str:
        """
        Plot volatility comparison
        
        Args:
            df: DataFrame with market data
            save_path: Path to save the figure
            
        Returns:
            Path to saved figure
        """
        if df.empty or 'Volatility' not in df.columns:
            logger.warning("No volatility data to plot")
            return ""
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        for symbol in df['Symbol'].unique():
            symbol_data = df[df['Symbol'] == symbol]
            if not symbol_data.empty:
                ax.plot(symbol_data['Date'], symbol_data['Volatility'] * 100,
                       label=symbol, linewidth=2)
        
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel('Volatility (%)', fontsize=12, fontweight='bold')
        ax.set_title('Historical Volatility (20-day)', fontsize=14, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path is None:
            save_path = f"{self.output_dir}/volatility_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        plt.savefig(save_path, bbox_inches='tight')
        plt.close()
        logger.info(f"Volatility chart saved to {save_path}")
        
        return save_path
    
    def create_dashboard(self, df: pd.DataFrame, summary_df: pd.DataFrame, 
                        save_path: Optional[str] = None) -> str:
        """
        Create a comprehensive dashboard
        
        Args:
            df: DataFrame with market data
            summary_df: Summary statistics DataFrame
            save_path: Path to save the figure
            
        Returns:
            Path to saved figure
        """
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        # Price history
        ax1 = fig.add_subplot(gs[0, :])
        for symbol in df['Symbol'].unique():
            symbol_data = df[df['Symbol'] == symbol]
            ax1.plot(symbol_data['Date'], symbol_data['Close'], label=symbol, linewidth=2)
        ax1.set_title('Price History', fontsize=12, fontweight='bold')
        ax1.legend(loc='best')
        ax1.grid(True, alpha=0.3)
        
        # Returns comparison
        ax2 = fig.add_subplot(gs[1, 0])
        if 'Cumulative_Return' in df.columns:
            for symbol in df['Symbol'].unique():
                symbol_data = df[df['Symbol'] == symbol]
                ax2.plot(symbol_data['Date'], symbol_data['Cumulative_Return'] * 100, 
                        label=symbol, linewidth=2)
        ax2.set_title('Cumulative Returns', fontsize=12, fontweight='bold')
        ax2.axhline(y=0, color='black', linestyle='--', linewidth=1)
        ax2.grid(True, alpha=0.3)
        
        # Performance bar chart
        ax3 = fig.add_subplot(gs[1, 1])
        if not summary_df.empty and 'Total_Return_%' in summary_df.columns:
            colors = ['green' if x > 0 else 'red' for x in summary_df['Total_Return_%']]
            ax3.bar(summary_df['Symbol'], summary_df['Total_Return_%'], color=colors, alpha=0.7)
            ax3.set_title('Total Return (%)', fontsize=12, fontweight='bold')
            ax3.axhline(y=0, color='black', linestyle='--', linewidth=1)
            ax3.grid(True, alpha=0.3)
        
        # Volatility
        ax4 = fig.add_subplot(gs[2, 0])
        if 'Volatility' in df.columns:
            for symbol in df['Symbol'].unique():
                symbol_data = df[df['Symbol'] == symbol]
                ax4.plot(symbol_data['Date'], symbol_data['Volatility'] * 100, 
                        label=symbol, linewidth=2)
        ax4.set_title('Volatility', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3)
        
        # Volume comparison
        ax5 = fig.add_subplot(gs[2, 1])
        if not summary_df.empty and 'Avg_Volume' in summary_df.columns:
            ax5.bar(summary_df['Symbol'], summary_df['Avg_Volume'], color='steelblue', alpha=0.7)
            ax5.set_title('Average Volume', fontsize=12, fontweight='bold')
            ax5.grid(True, alpha=0.3)
        
        if save_path is None:
            save_path = f"{self.output_dir}/dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        plt.savefig(save_path, bbox_inches='tight')
        plt.close()
        logger.info(f"Dashboard saved to {save_path}")
        
        return save_path
