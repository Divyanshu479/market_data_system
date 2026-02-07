"""
Database Module - Manages data storage and retrieval
"""

import sqlite3
import pandas as pd
from datetime import datetime
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages SQLite database operations"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.create_tables()
    
    def get_connection(self):
        """Create database connection"""
        return sqlite3.connect(self.db_path)
    
    def create_tables(self):
        """Create necessary database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Market data table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS market_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                date DATE NOT NULL,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume INTEGER,
                daily_return REAL,
                ma_7 REAL,
                ma_20 REAL,
                volatility REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(symbol, date)
            )
        ''')
        
        # Company info table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS company_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT UNIQUE NOT NULL,
                name TEXT,
                sector TEXT,
                industry TEXT,
                market_cap REAL,
                pe_ratio REAL,
                dividend_yield REAL,
                week_52_high REAL,
                week_52_low REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Reports log table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reports_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_type TEXT,
                report_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database tables created successfully")
    
    def save_market_data(self, df: pd.DataFrame):
        """
        Save market data to database
        
        Args:
            df: DataFrame with market data
        """
        if df.empty:
            logger.warning("No data to save")
            return
        
        conn = self.get_connection()
        
        # Prepare data for insertion
        df_to_save = df.copy()
        df_to_save.columns = df_to_save.columns.str.lower()
        
        # Select relevant columns
        columns_to_save = ['symbol', 'date', 'open', 'high', 'low', 'close', 
                          'volume', 'daily_return', 'ma_7', 'ma_20', 'volatility']
        
        # Filter columns that exist
        columns_to_save = [col for col in columns_to_save if col in df_to_save.columns]
        df_to_save = df_to_save[columns_to_save]
        
        try:
            df_to_save.to_sql('market_data', conn, if_exists='append', index=False)
            logger.info(f"Saved {len(df_to_save)} records to database")
        except sqlite3.IntegrityError:
            # Handle duplicates by updating
            for _, row in df_to_save.iterrows():
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO market_data 
                    (symbol, date, open, high, low, close, volume, daily_return, ma_7, ma_20, volatility)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', tuple(row))
            conn.commit()
            logger.info(f"Updated {len(df_to_save)} records in database")
        finally:
            conn.close()
    
    def save_company_info(self, info_dict: dict):
        """
        Save company information to database
        
        Args:
            info_dict: Dictionary with company info
        """
        if not info_dict:
            return
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO company_info 
                (symbol, name, sector, industry, market_cap, pe_ratio, 
                 dividend_yield, week_52_high, week_52_low, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                info_dict.get('symbol'),
                info_dict.get('name'),
                info_dict.get('sector'),
                info_dict.get('industry'),
                info_dict.get('market_cap'),
                info_dict.get('pe_ratio'),
                info_dict.get('dividend_yield'),
                info_dict.get('52_week_high'),
                info_dict.get('52_week_low'),
                datetime.now()
            ))
            conn.commit()
            logger.info(f"Saved company info for {info_dict.get('symbol')}")
        except Exception as e:
            logger.error(f"Error saving company info: {str(e)}")
        finally:
            conn.close()
    
    def get_market_data(self, symbol: Optional[str] = None, 
                       start_date: Optional[str] = None,
                       end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Retrieve market data from database
        
        Args:
            symbol: Stock symbol (optional)
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            DataFrame with market data
        """
        conn = self.get_connection()
        
        query = "SELECT * FROM market_data WHERE 1=1"
        params = []
        
        if symbol:
            query += " AND symbol = ?"
            params.append(symbol)
        
        if start_date:
            query += " AND date >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND date <= ?"
            params.append(end_date)
        
        query += " ORDER BY date"
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        return df
    
    def get_company_info(self, symbol: Optional[str] = None) -> pd.DataFrame:
        """
        Retrieve company information
        
        Args:
            symbol: Stock symbol (optional)
            
        Returns:
            DataFrame with company info
        """
        conn = self.get_connection()
        
        if symbol:
            query = "SELECT * FROM company_info WHERE symbol = ?"
            df = pd.read_sql_query(query, conn, params=[symbol])
        else:
            query = "SELECT * FROM company_info"
            df = pd.read_sql_query(query, conn)
        
        conn.close()
        return df
    
    def log_report(self, report_type: str, report_path: str):
        """
        Log report generation
        
        Args:
            report_type: Type of report
            report_path: Path to generated report
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO reports_log (report_type, report_path, created_at)
            VALUES (?, ?, ?)
        ''', (report_type, report_path, datetime.now()))
        
        conn.commit()
        conn.close()
        logger.info(f"Logged report: {report_type}")
    
    def cleanup_old_data(self, days: int = 90):
        """
        Remove data older than specified days
        
        Args:
            days: Number of days to keep
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cutoff_date = (datetime.now() - pd.Timedelta(days=days)).strftime('%Y-%m-%d')
        
        cursor.execute('DELETE FROM market_data WHERE date < ?', (cutoff_date,))
        deleted_rows = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        logger.info(f"Cleaned up {deleted_rows} old records")
