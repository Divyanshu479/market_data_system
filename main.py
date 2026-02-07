"""
Main Application - Market Data Automation & Reporting System
"""

import logging
import sys
from datetime import datetime
import pandas as pd

# Import modules
from config import *
from data_fetcher import MarketDataFetcher, DataAggregator
from database import DatabaseManager
from visualizer import MarketVisualizer
from report_generator import ReportGenerator
from scheduler import AutomationManager

# Setup logging
logging.basicConfig(
    level=LOG_LEVEL,
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(os.path.join(LOGS_DIR, f'market_system_{datetime.now().strftime("%Y%m%d")}.log')),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class MarketDataSystem:
    """Main application class"""
    
    def __init__(self):
        """Initialize the system"""
        logger.info("Initializing Market Data System")
        
        # Initialize components
        self.data_fetcher = MarketDataFetcher(SYMBOLS)
        self.database = DatabaseManager(DATABASE_PATH)
        self.visualizer = MarketVisualizer(REPORTS_DIR)
        self.report_generator = ReportGenerator(REPORTS_DIR)
        self.automation_manager = AutomationManager(
            self.data_fetcher,
            self.database,
            self.visualizer,
            self.report_generator
        )
        
        logger.info("Market Data System initialized successfully")
    
    def fetch_data(self, period='1mo'):
        """
        Fetch and store market data
        
        Args:
            period: Time period for historical data
        """
        logger.info(f"Fetching market data for period: {period}")
        
        # Fetch data
        df = self.data_fetcher.fetch_multiple_symbols(period=period)
        
        if df.empty:
            logger.warning("No data fetched")
            return None
        
        # Calculate metrics
        df = self.data_fetcher.calculate_metrics(df)
        
        # Save to database
        self.database.save_market_data(df)
        
        # Fetch and save company info
        for symbol in SYMBOLS:
            company_info = self.data_fetcher.fetch_company_info(symbol)
            if company_info:
                self.database.save_company_info(company_info)
        
        logger.info(f"Fetched and stored data for {len(SYMBOLS)} symbols")
        return df
    
    def generate_report(self, format='all'):
        """
        Generate market report
        
        Args:
            format: Report format ('html', 'excel', 'text', or 'all')
        """
        logger.info(f"Generating report in format: {format}")
        
        # Get data from database
        from datetime import timedelta
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        market_data = self.database.get_market_data(start_date=start_date, end_date=end_date)
        company_info = self.database.get_company_info()
        
        if market_data.empty:
            logger.warning("No data available for report generation")
            return
        
        # Prepare data
        market_data['Date'] = pd.to_datetime(market_data['date'])
        market_data['Symbol'] = market_data['symbol']
        market_data['Close'] = market_data['close']
        market_data['High'] = market_data['high']
        market_data['Low'] = market_data['low']
        market_data['Volume'] = market_data['volume']
        
        if 'daily_return' in market_data.columns:
            market_data['Daily_Return'] = market_data['daily_return']
            market_data['Cumulative_Return'] = (1 + market_data['Daily_Return']).groupby(market_data['Symbol']).cumprod() - 1
        
        if 'volatility' in market_data.columns:
            market_data['Volatility'] = market_data['volatility']
        
        # Create summary
        aggregator = DataAggregator()
        summary_df = aggregator.create_summary(market_data)
        
        # Generate visualizations
        chart_paths = {}
        
        try:
            chart_paths['Dashboard'] = self.visualizer.create_dashboard(market_data, summary_df)
            chart_paths['Price History'] = self.visualizer.plot_price_history(market_data)
            
            if 'Cumulative_Return' in market_data.columns:
                chart_paths['Returns Comparison'] = self.visualizer.plot_returns_comparison(market_data)
            
            chart_paths['Volume Analysis'] = self.visualizer.plot_volume_analysis(market_data)
            
            if 'Volatility' in market_data.columns:
                chart_paths['Volatility'] = self.visualizer.plot_volatility(market_data)
            
            # Generate moving averages for each symbol
            for symbol in SYMBOLS:
                ma_chart = self.visualizer.plot_moving_averages(market_data, symbol)
                chart_paths[f'{symbol} Moving Averages'] = ma_chart
                
        except Exception as e:
            logger.error(f"Error generating charts: {str(e)}")
        
        # Generate reports
        report_paths = []
        
        try:
            if format in ['html', 'all']:
                html_report = self.report_generator.generate_html_report(
                    summary_df, chart_paths, company_info
                )
                self.database.log_report('html', html_report)
                report_paths.append(html_report)
                logger.info(f"HTML report: {html_report}")
            
            if format in ['excel', 'all']:
                excel_report = self.report_generator.generate_excel_report(
                    market_data, summary_df, company_info
                )
                self.database.log_report('excel', excel_report)
                report_paths.append(excel_report)
                logger.info(f"Excel report: {excel_report}")
            
            if format in ['text', 'all']:
                text_report = self.report_generator.generate_text_report(
                    summary_df, company_info
                )
                self.database.log_report('text', text_report)
                report_paths.append(text_report)
                logger.info(f"Text report: {text_report}")
            
            logger.info("Report generation completed successfully")
            return report_paths
            
        except Exception as e:
            logger.error(f"Error generating reports: {str(e)}")
            return None
    
    def start_automation(self):
        """Start automated data fetching and reporting"""
        logger.info("Starting automation")
        self.automation_manager.start_automation()
        
        print("\n" + "="*60)
        print("Market Data Automation System - Running")
        print("="*60)
        print(f"Monitoring {len(SYMBOLS)} symbols: {', '.join(SYMBOLS)}")
        print(f"Data refresh: Every hour")
        print(f"Daily reports: Generated at 6:00 PM")
        print(f"Reports directory: {REPORTS_DIR}")
        print(f"Database: {DATABASE_PATH}")
        print("\nPress Ctrl+C to stop...")
        print("="*60 + "\n")
        
        try:
            # Keep the main thread alive
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
            self.automation_manager.stop_automation()
            print("\nAutomation stopped gracefully")
    
    def run_once(self):
        """Run data fetch and report generation once"""
        logger.info("Running one-time execution")
        
        print("\n" + "="*60)
        print("Market Data System - One-time Execution")
        print("="*60)
        
        # Fetch data
        print("\n1. Fetching market data...")
        df = self.fetch_data(period='3mo')
        
        if df is not None:
            print(f"   ✓ Fetched data for {len(SYMBOLS)} symbols")
        
        # Generate report
        print("\n2. Generating reports...")
        report_paths = self.generate_report(format='all')
        
        if report_paths:
            print(f"   ✓ Generated {len(report_paths)} report(s)")
            for path in report_paths:
                print(f"     - {os.path.basename(path)}")
        
        print("\n" + "="*60)
        print("Execution completed!")
        print(f"Reports saved to: {REPORTS_DIR}")
        print("="*60 + "\n")


def main():
    """Main entry point"""
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║   Market Data Automation & Reporting System              ║
    ║   Version 1.0                                            ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Initialize system
    system = MarketDataSystem()
    
    # Display menu
    print("\nSelect execution mode:")
    print("1. Run once (fetch data and generate reports)")
    print("2. Start automation (continuous monitoring)")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == '1':
        system.run_once()
    elif choice == '2':
        system.start_automation()
    elif choice == '3':
        print("Exiting...")
    else:
        print("Invalid choice. Exiting...")


if __name__ == "__main__":
    main()
