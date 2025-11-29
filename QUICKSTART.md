# Quick Start Guide

Get up and running with the Campaign Performance Analysis tool in minutes!

## Prerequisites

- Python 3.8+
- pip

## Installation (2 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt
```

## Basic Usage (5 minutes)

### Step 1: Run the Main Analysis

```bash
python campaign_analysis.py
```

This will generate:
- `weekly_report.csv` - Weekly aggregated metrics
- `anomalies_zscore.csv` - Anomalies detected using Z-score
- `anomalies_iqr.csv` - Anomalies detected using IQR
- `campaign_summary.csv` - Summary by campaign/platform
- `integrated_campaign_analysis.csv` - Combined with leads data

### Step 2: Review the Output

Open any of the generated CSV files in Excel, Google Sheets, or your preferred tool.

## Advanced Usage

### Customize Anomaly Detection

Edit `campaign_analysis.py` and modify the threshold:

```python
# More sensitive (detects more anomalies)
anomalies = analyzer.detect_anomalies(method='zscore', threshold=2.0)

# Less sensitive (detects fewer anomalies)
anomalies = analyzer.detect_anomalies(method='zscore', threshold=4.0)
```

### Export to Analytics Platforms

**GA4 (Google Analytics 4):**
```bash
export GA4_MEASUREMENT_ID='your-id'
export GA4_API_SECRET='your-secret'
python ga4_synthetic_events.py
```

**Amplitude:**
```bash
export AMPLITUDE_API_KEY='your-key'
python amplitude_import_campaign_id.py
```

## Understanding the Output

### Weekly Report Columns

- `week_start`: Start date of the week
- `campaign_id`: Campaign identifier
- `platform`: Advertising platform
- `spend`, `impressions`, `clicks`, `conversions`: Raw metrics
- `ctr`: Click-through rate (%)
- `cpc`: Cost per click
- `cpa`: Cost per acquisition
- `conversion_rate`: Conversion rate (%)

### Anomaly Files

Anomaly files contain records where performance metrics deviated significantly from normal patterns. Review these to identify:
- Sudden spikes or drops in performance
- Unusual spending patterns
- Conversion anomalies

## Troubleshooting

**Problem**: "File not found" error
- **Solution**: Ensure CSV files are in the same directory as the script

**Problem**: "No module named 'pandas'"
- **Solution**: Run `pip install -r requirements.txt`

**Problem**: Division by zero warnings
- **Solution**: Normal for campaigns with zero clicks/conversions. Metrics will show NaN.

## Next Steps

1. Review the generated reports
2. Investigate detected anomalies
3. Adjust campaign strategies based on insights
4. Set up automated weekly runs (cron job, scheduled task, etc.)

## Need Help?

See the full [README.md](README.md) for detailed documentation.

