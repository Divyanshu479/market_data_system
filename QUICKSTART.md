# Quick Start Guide

## Getting Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the System
```bash
python main.py
```

### Step 3: Choose Mode
- **Option 1**: Run once (immediate execution)
- **Option 2**: Automated mode (continuous monitoring)

That's it! Your first report will be generated in the `reports/` directory.

---

## What You Get

After running the system, you'll find:

### 📁 In the `reports/` folder:
- **HTML Report**: Beautiful web-based report with charts
- **Excel Report**: Multi-sheet spreadsheet with all data
- **Chart Images**: Individual PNG files for each visualization

### 📁 In the `data/` folder:
- **SQLite Database**: All historical data stored locally

### 📁 In the `logs/` folder:
- **Log Files**: System activity and error logs

---

## Common Commands

### Fetch Data Only
```python
python -c "from main import MarketDataSystem; s = MarketDataSystem(); s.fetch_data()"
```

### Generate Report Only
```python
python -c "from main import MarketDataSystem; s = MarketDataSystem(); s.generate_report()"
```

### Run Examples
```bash
python examples.py
```

---

## Configuration

Edit `config.py` to customize:

```python
# Change symbols
SYMBOLS = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']

# Change data refresh interval (seconds)
DATA_REFRESH_INTERVAL = 300  # 5 minutes
```

---

## Viewing Reports

### HTML Report
Open any `.html` file in the `reports/` folder with your web browser:
```bash
# On Mac
open reports/market_report_*.html

# On Linux
xdg-open reports/market_report_*.html

# On Windows
start reports/market_report_*.html
```

### Excel Report
Open with Microsoft Excel or any spreadsheet application:
```bash
# On Mac
open reports/market_report_*.xlsx
```

---

## Troubleshooting

### Issue: Module not found
```bash
pip install -r requirements.txt
```

### Issue: No data fetched
- Check internet connection
- Verify stock symbols are valid
- Try running during market hours

### Issue: Permission denied
```bash
chmod +x main.py
```

---

## Next Steps

1. ✅ Run the system once to test
2. ✅ Check the generated reports
3. ✅ Customize symbols in `config.py`
4. ✅ Set up automation for daily reports
5. ✅ Explore the examples script

---

## Key Features

- ✨ **Automated Data Fetching**: Hourly updates
- 📊 **Beautiful Visualizations**: 6+ chart types
- 📝 **Multiple Report Formats**: HTML, Excel, Text
- 🗄️ **Database Storage**: SQLite for history
- ⏰ **Task Scheduling**: Set it and forget it
- 📈 **Advanced Metrics**: Returns, volatility, moving averages

---

## Support

Check the full `README.md` for detailed documentation.

For issues:
1. Check logs in `logs/` folder
2. Review the examples in `examples.py`
3. Verify configuration in `config.py`

---

**Happy analyzing! 📊🚀**
