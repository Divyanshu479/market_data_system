"""
Example Usage Script - Demonstrates system capabilities
"""

import sys
import logging
from datetime import datetime

# Import system modules
from config import *
from data_fetcher import MarketDataFetcher, DataAggregator
from database import DatabaseManager
from visualizer import MarketVisualizer
from report_generator import ReportGenerator

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def example_1_fetch_data():
    """Example 1: Fetch and display current market data"""
    print("\n" + "="*60)
    print("Example 1: Fetching Current Market Data")
    print("="*60)
    
    symbols = ['AAPL', 'GOOGL', 'MSFT']
    fetcher = MarketDataFetcher(symbols)
    
    # Fetch current prices
    print("\nCurrent Prices:")
    prices = fetcher.fetch_current_prices()
    for symbol, price in prices.items():
        print(f"  {symbol}: ${price:.2f}")
    
    # Fetch historical data
    print("\nFetching 1-month historical data...")
    df = fetcher.fetch_multiple_symbols(period='1mo')
    
    if not df.empty:
        print(f"\nFetched {len(df)} records")
        print("\nFirst few records:")
        print(df.head())
        
        # Calculate metrics
        df = fetcher.calculate_metrics(df)
        print("\nData with calculated metrics:")
        print(df[['Symbol', 'Date', 'Close', 'Daily_Return', 'MA_7']].tail())


def example_2_database_operations():
    """Example 2: Database storage and retrieval"""
    print("\n" + "="*60)
    print("Example 2: Database Operations")
    print("="*60)
    
    db = DatabaseManager(DATABASE_PATH)
    fetcher = MarketDataFetcher(['AAPL', 'TSLA'])
    
    # Fetch and store data
    print("\nFetching data...")
    df = fetcher.fetch_multiple_symbols(period='5d')
    df = fetcher.calculate_metrics(df)
    
    print("Saving to database...")
    db.save_market_data(df)
    
    # Retrieve data
    print("\nRetrieving data from database...")
    stored_data = db.get_market_data(symbol='AAPL')
    print(f"Retrieved {len(stored_data)} records for AAPL")
    print(stored_data.tail())
    
    # Save company info
    print("\nFetching and saving company information...")
    for symbol in ['AAPL', 'TSLA']:
        info = fetcher.fetch_company_info(symbol)
        if info:
            db.save_company_info(info)
            print(f"  Saved info for {symbol}: {info.get('name')}")


def example_3_visualizations():
    """Example 3: Create various visualizations"""
    print("\n" + "="*60)
    print("Example 3: Creating Visualizations")
    print("="*60)
    
    # Setup
    fetcher = MarketDataFetcher(['AAPL', 'GOOGL', 'MSFT'])
    visualizer = MarketVisualizer(REPORTS_DIR)
    
    # Fetch data
    print("\nFetching data for visualization...")
    df = fetcher.fetch_multiple_symbols(period='2mo')
    df = fetcher.calculate_metrics(df)
    
    if not df.empty:
        # Create price history chart
        print("Creating price history chart...")
        price_chart = visualizer.plot_price_history(df)
        print(f"  Saved to: {price_chart}")
        
        # Create returns comparison
        if 'Cumulative_Return' in df.columns:
            print("Creating returns comparison chart...")
            returns_chart = visualizer.plot_returns_comparison(df)
            print(f"  Saved to: {returns_chart}")
        
        # Create volume analysis
        print("Creating volume analysis chart...")
        volume_chart = visualizer.plot_volume_analysis(df)
        print(f"  Saved to: {volume_chart}")
        
        # Create volatility chart
        if 'Volatility' in df.columns:
            print("Creating volatility chart...")
            volatility_chart = visualizer.plot_volatility(df)
            print(f"  Saved to: {volatility_chart}")


def example_4_generate_reports():
    """Example 4: Generate various report formats"""
    print("\n" + "="*60)
    print("Example 4: Generating Reports")
    print("="*60)
    
    # Setup
    fetcher = MarketDataFetcher(['AAPL', 'GOOGL', 'TSLA'])
    visualizer = MarketVisualizer(REPORTS_DIR)
    report_gen = ReportGenerator(REPORTS_DIR)
    aggregator = DataAggregator()
    
    # Fetch data
    print("\nFetching data...")
    df = fetcher.fetch_multiple_symbols(period='1mo')
    df = fetcher.calculate_metrics(df)
    
    # Create summary
    summary_df = aggregator.create_summary(df)
    print("\nSummary Statistics:")
    print(summary_df)
    
    # Generate charts
    print("\nGenerating charts...")
    chart_paths = {
        'Price History': visualizer.plot_price_history(df),
        'Volume Analysis': visualizer.plot_volume_analysis(df)
    }
    
    # Fetch company info
    company_info_list = []
    for symbol in ['AAPL', 'GOOGL', 'TSLA']:
        info = fetcher.fetch_company_info(symbol)
        if info:
            company_info_list.append(info)
    
    import pandas as pd
    company_info_df = pd.DataFrame(company_info_list)
    
    # Generate reports
    print("\nGenerating HTML report...")
    html_report = report_gen.generate_html_report(summary_df, chart_paths, company_info_df)
    print(f"  Saved to: {html_report}")
    
    print("\nGenerating Excel report...")
    excel_report = report_gen.generate_excel_report(df, summary_df, company_info_df)
    print(f"  Saved to: {excel_report}")
    
    print("\nGenerating text report...")
    text_report = report_gen.generate_text_report(summary_df, company_info_df)
    print(f"  Saved to: {text_report}")


def example_5_analysis():
    """Example 5: Perform detailed analysis"""
    print("\n" + "="*60)
    print("Example 5: Detailed Analysis")
    print("="*60)
    
    fetcher = MarketDataFetcher(['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA'])
    aggregator = DataAggregator()
    
    # Fetch data
    print("\nFetching 3-month historical data...")
    df = fetcher.fetch_multiple_symbols(period='3mo')
    df = fetcher.calculate_metrics(df)
    
    # Create summary
    summary_df = aggregator.create_summary(df)
    
    print("\n📊 Performance Summary:")
    print("-" * 60)
    for _, row in summary_df.iterrows():
        symbol = row['Symbol']
        total_return = row['Total_Return_%']
        volatility = row['Volatility'] * 100
        
        performance = "📈" if total_return > 0 else "📉"
        print(f"\n{performance} {symbol}:")
        print(f"  Total Return: {total_return:.2f}%")
        print(f"  Start Price: ${row['Start_Price']:.2f}")
        print(f"  End Price: ${row['End_Price']:.2f}")
        print(f"  Max Price: ${row['Max_Price']:.2f}")
        print(f"  Min Price: ${row['Min_Price']:.2f}")
        print(f"  Volatility: {volatility:.2f}%")
        print(f"  Avg Volume: {row['Avg_Volume']:,.0f}")
    
    # Find best and worst performers
    best_performer = summary_df.loc[summary_df['Total_Return_%'].idxmax()]
    worst_performer = summary_df.loc[summary_df['Total_Return_%'].idxmin()]
    
    print("\n" + "="*60)
    print(f"🏆 Best Performer: {best_performer['Symbol']} ({best_performer['Total_Return_%']:.2f}%)")
    print(f"📉 Worst Performer: {worst_performer['Symbol']} ({worst_performer['Total_Return_%']:.2f}%)")
    print("="*60)


def main():
    """Run all examples"""
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║   Market Data System - Usage Examples                    ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    print("\nSelect an example to run:")
    print("1. Fetch current market data")
    print("2. Database operations")
    print("3. Create visualizations")
    print("4. Generate reports")
    print("5. Detailed analysis")
    print("6. Run all examples")
    print("0. Exit")
    
    choice = input("\nEnter your choice (0-6): ").strip()
    
    examples = {
        '1': example_1_fetch_data,
        '2': example_2_database_operations,
        '3': example_3_visualizations,
        '4': example_4_generate_reports,
        '5': example_5_analysis
    }
    
    if choice == '6':
        for func in examples.values():
            try:
                func()
            except Exception as e:
                logger.error(f"Error running example: {str(e)}")
        print("\n✅ All examples completed!")
    elif choice in examples:
        try:
            examples[choice]()
            print("\n✅ Example completed!")
        except Exception as e:
            logger.error(f"Error running example: {str(e)}")
    elif choice == '0':
        print("Exiting...")
    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()
