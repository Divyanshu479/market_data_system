"""
Scheduler Module - Automates data fetching and report generation
"""

import schedule
import time
import logging
from datetime import datetime
from typing import Callable
import threading

logger = logging.getLogger(__name__)


class TaskScheduler:
    """Schedules and executes automated tasks"""
    
    def __init__(self):
        self.jobs = []
        self.is_running = False
        self.thread = None
    
    def add_daily_task(self, time_str: str, task: Callable, task_name: str = "Task"):
        """
        Add a daily scheduled task
        
        Args:
            time_str: Time in HH:MM format (e.g., "09:00")
            task: Function to execute
            task_name: Name of the task for logging
        """
        job = schedule.every().day.at(time_str).do(self._wrapped_task, task, task_name)
        self.jobs.append(job)
        logger.info(f"Scheduled daily task '{task_name}' at {time_str}")
    
    def add_hourly_task(self, task: Callable, task_name: str = "Task"):
        """
        Add an hourly scheduled task
        
        Args:
            task: Function to execute
            task_name: Name of the task for logging
        """
        job = schedule.every().hour.do(self._wrapped_task, task, task_name)
        self.jobs.append(job)
        logger.info(f"Scheduled hourly task '{task_name}'")
    
    def add_interval_task(self, minutes: int, task: Callable, task_name: str = "Task"):
        """
        Add a task that runs at regular intervals
        
        Args:
            minutes: Interval in minutes
            task: Function to execute
            task_name: Name of the task for logging
        """
        job = schedule.every(minutes).minutes.do(self._wrapped_task, task, task_name)
        self.jobs.append(job)
        logger.info(f"Scheduled task '{task_name}' every {minutes} minutes")
    
    def add_weekly_task(self, day: str, time_str: str, task: Callable, task_name: str = "Task"):
        """
        Add a weekly scheduled task
        
        Args:
            day: Day of week (monday, tuesday, etc.)
            time_str: Time in HH:MM format
            task: Function to execute
            task_name: Name of the task for logging
        """
        day_func = getattr(schedule.every(), day.lower())
        job = day_func.at(time_str).do(self._wrapped_task, task, task_name)
        self.jobs.append(job)
        logger.info(f"Scheduled weekly task '{task_name}' on {day} at {time_str}")
    
    def _wrapped_task(self, task: Callable, task_name: str):
        """
        Wrapper for tasks to add logging and error handling
        
        Args:
            task: Function to execute
            task_name: Name of the task
        """
        try:
            logger.info(f"Starting task: {task_name}")
            start_time = time.time()
            task()
            elapsed_time = time.time() - start_time
            logger.info(f"Completed task: {task_name} (took {elapsed_time:.2f}s)")
        except Exception as e:
            logger.error(f"Error in task {task_name}: {str(e)}", exc_info=True)
    
    def start(self):
        """Start the scheduler in a separate thread"""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        self.is_running = True
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()
        logger.info("Scheduler started")
    
    def _run_scheduler(self):
        """Run the scheduler loop"""
        while self.is_running:
            schedule.run_pending()
            time.sleep(1)
    
    def stop(self):
        """Stop the scheduler"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Scheduler stopped")
    
    def run_once(self):
        """Run all pending tasks once"""
        schedule.run_pending()
        logger.info("Ran all pending tasks once")
    
    def clear_all(self):
        """Clear all scheduled jobs"""
        schedule.clear()
        self.jobs = []
        logger.info("Cleared all scheduled jobs")
    
    def list_jobs(self):
        """List all scheduled jobs"""
        jobs_info = []
        for job in schedule.jobs:
            jobs_info.append({
                'next_run': job.next_run,
                'interval': job.interval,
                'unit': job.unit
            })
        return jobs_info


class AutomationManager:
    """Manages automated workflows"""
    
    def __init__(self, data_fetcher, database, visualizer, report_generator):
        self.data_fetcher = data_fetcher
        self.database = database
        self.visualizer = visualizer
        self.report_generator = report_generator
        self.scheduler = TaskScheduler()
    
    def fetch_and_store_data(self):
        """Fetch market data and store in database"""
        logger.info("Starting data fetch and store workflow")
        
        # Fetch data
        df = self.data_fetcher.fetch_multiple_symbols(period='1mo')
        
        if not df.empty:
            # Calculate metrics
            df = self.data_fetcher.calculate_metrics(df)
            
            # Save to database
            self.database.save_market_data(df)
            
            logger.info(f"Fetched and stored data for {len(df['Symbol'].unique())} symbols")
        else:
            logger.warning("No data fetched")
    
    def generate_daily_report(self):
        """Generate daily report with visualizations"""
        logger.info("Starting daily report generation")
        
        # Get data from database
        from datetime import timedelta
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        market_data = self.database.get_market_data(start_date=start_date, end_date=end_date)
        company_info = self.database.get_company_info()
        
        if market_data.empty:
            logger.warning("No data available for report generation")
            return
        
        # Ensure Date column is datetime
        market_data['Date'] = pd.to_datetime(market_data['date'])
        market_data['Symbol'] = market_data['symbol']
        market_data['Close'] = market_data['close']
        market_data['Volume'] = market_data['volume']
        
        # Create summary
        from data_fetcher import DataAggregator
        aggregator = DataAggregator()
        summary_df = aggregator.create_summary(market_data)
        
        # Generate charts
        chart_paths = {}
        
        try:
            chart_paths['Dashboard'] = self.visualizer.create_dashboard(market_data, summary_df)
            chart_paths['Price History'] = self.visualizer.plot_price_history(market_data)
            
            if 'Cumulative_Return' in market_data.columns:
                chart_paths['Returns Comparison'] = self.visualizer.plot_returns_comparison(market_data)
            
            if 'Volatility' in market_data.columns:
                chart_paths['Volatility'] = self.visualizer.plot_volatility(market_data)
        except Exception as e:
            logger.error(f"Error generating charts: {str(e)}")
        
        # Generate reports
        try:
            html_report = self.report_generator.generate_html_report(
                summary_df, chart_paths, company_info
            )
            self.database.log_report('html', html_report)
            
            excel_report = self.report_generator.generate_excel_report(
                market_data, summary_df, company_info
            )
            self.database.log_report('excel', excel_report)
            
            logger.info("Daily report generated successfully")
        except Exception as e:
            logger.error(f"Error generating reports: {str(e)}")
    
    def setup_automation(self):
        """Setup automated tasks"""
        # Fetch data every hour
        self.scheduler.add_hourly_task(
            self.fetch_and_store_data,
            "Hourly Data Fetch"
        )
        
        # Generate report daily at 6 PM
        self.scheduler.add_daily_task(
            "18:00",
            self.generate_daily_report,
            "Daily Report Generation"
        )
        
        logger.info("Automation setup complete")
    
    def start_automation(self):
        """Start automated workflows"""
        self.setup_automation()
        self.scheduler.start()
        logger.info("Automation started")
    
    def stop_automation(self):
        """Stop automated workflows"""
        self.scheduler.stop()
        logger.info("Automation stopped")
