"""
Report Generator Module - Creates automated reports
"""

from datetime import datetime
import pandas as pd
import os
import logging
from typing import List, Dict
from jinja2 import Template

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates various types of reports"""
    
    def __init__(self, reports_dir: str):
        self.reports_dir = reports_dir
    
    def generate_html_report(self, summary_df: pd.DataFrame, chart_paths: Dict[str, str],
                            company_info: pd.DataFrame = None) -> str:
        """
        Generate HTML report
        
        Args:
            summary_df: Summary statistics DataFrame
            chart_paths: Dictionary with chart file paths
            company_info: Company information DataFrame
            
        Returns:
            Path to generated HTML report
        """
        html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Market Data Report - {{ date }}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .header {
            background-color: #2c3e50;
            color: white;
            padding: 20px;
            text-align: center;
            border-radius: 5px;
        }
        .container {
            background-color: white;
            padding: 20px;
            margin-top: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #3498db;
            color: white;
        }
        tr:hover {
            background-color: #f5f5f5;
        }
        .positive {
            color: green;
            font-weight: bold;
        }
        .negative {
            color: red;
            font-weight: bold;
        }
        .chart {
            margin: 30px 0;
            text-align: center;
        }
        .chart img {
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 5px;
        }
        .section-title {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            margin-top: 30px;
        }
        .footer {
            text-align: center;
            margin-top: 30px;
            color: #7f8c8d;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Market Data Analysis Report</h1>
        <p>Generated on {{ date }}</p>
    </div>
    
    <div class="container">
        <h2 class="section-title">Executive Summary</h2>
        <table>
            <thead>
                <tr>
                    <th>Symbol</th>
                    <th>Start Price</th>
                    <th>End Price</th>
                    <th>Total Return (%)</th>
                    <th>Max Price</th>
                    <th>Min Price</th>
                    <th>Avg Volume</th>
                </tr>
            </thead>
            <tbody>
                {% for row in summary_data %}
                <tr>
                    <td><strong>{{ row['Symbol'] }}</strong></td>
                    <td>${{ "%.2f"|format(row['Start_Price']) }}</td>
                    <td>${{ "%.2f"|format(row['End_Price']) }}</td>
                    <td class="{{ 'positive' if row['Total_Return_%'] > 0 else 'negative' }}">
                        {{ "%.2f"|format(row['Total_Return_%']) }}%
                    </td>
                    <td>${{ "%.2f"|format(row['Max_Price']) }}</td>
                    <td>${{ "%.2f"|format(row['Min_Price']) }}</td>
                    <td>{{ "{:,.0f}".format(row['Avg_Volume']) }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        
        {% if company_data %}
        <h2 class="section-title">Company Information</h2>
        <table>
            <thead>
                <tr>
                    <th>Symbol</th>
                    <th>Company Name</th>
                    <th>Sector</th>
                    <th>Industry</th>
                    <th>Market Cap</th>
                    <th>P/E Ratio</th>
                </tr>
            </thead>
            <tbody>
                {% for row in company_data %}
                <tr>
                    <td><strong>{{ row['symbol'] }}</strong></td>
                    <td>{{ row['name'] }}</td>
                    <td>{{ row['sector'] }}</td>
                    <td>{{ row['industry'] }}</td>
                    <td>${{ "{:,.0f}".format(row['market_cap']) }}</td>
                    <td>{{ "%.2f"|format(row['pe_ratio']) }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endif %}
        
        <h2 class="section-title">Market Performance Visualizations</h2>
        
        {% for chart_name, chart_path in charts.items() %}
        <div class="chart">
            <h3>{{ chart_name }}</h3>
            <img src="{{ chart_path }}" alt="{{ chart_name }}">
        </div>
        {% endfor %}
    </div>
    
    <div class="footer">
        <p>This report was automatically generated by Market Data Automation System</p>
        <p>© {{ year }} - All data sourced from Yahoo Finance</p>
    </div>
</body>
</html>
        """
        
        # Prepare data
        summary_data = summary_df.to_dict('records') if not summary_df.empty else []
        company_data = company_info.to_dict('records') if company_info is not None and not company_info.empty else None
        
        # Render template
        template = Template(html_template)
        html_content = template.render(
            date=datetime.now().strftime('%B %d, %Y %I:%M %p'),
            year=datetime.now().year,
            summary_data=summary_data,
            company_data=company_data,
            charts=chart_paths
        )
        
        # Save report
        report_path = os.path.join(
            self.reports_dir,
            f"market_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        )
        
        with open(report_path, 'w') as f:
            f.write(html_content)
        
        logger.info(f"HTML report generated: {report_path}")
        return report_path
    
    def generate_excel_report(self, market_data: pd.DataFrame, summary_df: pd.DataFrame,
                             company_info: pd.DataFrame = None) -> str:
        """
        Generate Excel report with multiple sheets
        
        Args:
            market_data: Full market data DataFrame
            summary_df: Summary statistics DataFrame
            company_info: Company information DataFrame
            
        Returns:
            Path to generated Excel report
        """
        report_path = os.path.join(
            self.reports_dir,
            f"market_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        
        with pd.ExcelWriter(report_path, engine='openpyxl') as writer:
            # Summary sheet
            if not summary_df.empty:
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Market data sheet
            if not market_data.empty:
                market_data.to_excel(writer, sheet_name='Market Data', index=False)
            
            # Company info sheet
            if company_info is not None and not company_info.empty:
                company_info.to_excel(writer, sheet_name='Company Info', index=False)
            
            # Individual symbol sheets
            if not market_data.empty:
                for symbol in market_data['Symbol'].unique():
                    symbol_data = market_data[market_data['Symbol'] == symbol]
                    symbol_data.to_excel(writer, sheet_name=symbol[:31], index=False)
        
        logger.info(f"Excel report generated: {report_path}")
        return report_path
    
    def generate_text_report(self, summary_df: pd.DataFrame, 
                            company_info: pd.DataFrame = None) -> str:
        """
        Generate simple text report
        
        Args:
            summary_df: Summary statistics DataFrame
            company_info: Company information DataFrame
            
        Returns:
            Path to generated text report
        """
        report_path = os.path.join(
            self.reports_dir,
            f"market_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        with open(report_path, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("MARKET DATA ANALYSIS REPORT\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%B %d, %Y %I:%M %p')}\n\n")
            
            f.write("-" * 80 + "\n")
            f.write("SUMMARY STATISTICS\n")
            f.write("-" * 80 + "\n\n")
            
            if not summary_df.empty:
                f.write(summary_df.to_string(index=False))
                f.write("\n\n")
            
            if company_info is not None and not company_info.empty:
                f.write("-" * 80 + "\n")
                f.write("COMPANY INFORMATION\n")
                f.write("-" * 80 + "\n\n")
                f.write(company_info.to_string(index=False))
                f.write("\n\n")
            
            f.write("=" * 80 + "\n")
            f.write("End of Report\n")
            f.write("=" * 80 + "\n")
        
        logger.info(f"Text report generated: {report_path}")
        return report_path
