# Weekly Reporting and Anomaly Detection in Campaign Performance

A comprehensive Python project for analyzing digital marketing campaign performance data, generating weekly reports, and detecting anomalies using statistical methods.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Data Files](#data-files)
- [Scripts](#scripts)
- [Output Files](#output-files)
- [Configuration](#configuration)
- [Anomaly Detection Methods](#anomaly-detection-methods)
- [Contributing](#contributing)

## 🎯 Overview

This project provides a complete solution for:
- **Weekly Performance Reporting**: Aggregate campaign metrics by week, campaign, and platform
- **Anomaly Detection**: Identify unusual patterns in campaign performance using statistical methods
- **Multi-Platform Analysis**: Support for LinkedIn, Google Ads, Facebook, and other advertising platforms
- **Salesforce Integration**: Combine campaign performance with lead data for comprehensive ROI analysis
- **Data Export**: Export events to GA4 and Amplitude for further analysis

## ✨ Features

- **Automated Weekly Reports**: Generate aggregated weekly performance reports with key metrics
- **Statistical Anomaly Detection**: Two methods (Z-score and IQR) for identifying outliers
- **Performance Metrics**: Calculate CTR, CPC, CPA, conversion rates, and ROAS
- **Multi-Campaign Analysis**: Analyze multiple campaigns across different platforms
- **Data Integration**: Merge campaign performance with Salesforce leads data
- **Export Capabilities**: Send synthetic events to GA4 and import events to Amplitude

## 📁 Project Structure

```
.
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── campaign_analysis.py              # Main analysis script
├── ga4_synthetic_events.py          # GA4 event generator
├── amplitude_import_campaign_id.py  # Amplitude event importer
├── ad_platform_performance.csv      # Campaign performance data
├── salesforce_leads.csv             # Salesforce leads data
└── amplitude_events_campaign_id.csv # Amplitude events data
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables** (optional, for GA4 and Amplitude scripts):
   ```bash
   export GA4_MEASUREMENT_ID='your-measurement-id'
   export GA4_API_SECRET='your-api-secret'
   export AMPLITUDE_API_KEY='your-api-key'
   ```

   Or create a `.env` file (not included in repo for security):
   ```
   GA4_MEASUREMENT_ID=G-XXXXXXXXXX
   GA4_API_SECRET=your-ga4-api-secret
   AMPLITUDE_API_KEY=your-amplitude-api-key
   ```

## 💻 Usage

### Main Analysis Script

Run the main analysis script to generate weekly reports and detect anomalies:

```bash
python campaign_analysis.py
```

This will:
1. Load campaign performance data from `ad_platform_performance.csv`
2. Load Salesforce leads data from `salesforce_leads.csv` (if available)
3. Generate weekly aggregated reports
4. Detect anomalies using both Z-score and IQR methods
5. Create campaign summary statistics
6. Integrate leads data with performance metrics

### GA4 Synthetic Events

Generate and send synthetic events to Google Analytics 4:

```bash
python ga4_synthetic_events.py
```

**Note**: Requires `GA4_MEASUREMENT_ID` and `GA4_API_SECRET` environment variables.

### Amplitude Events Import

Import campaign events from CSV to Amplitude:

```bash
python amplitude_import_campaign_id.py
```

**Note**: Requires `AMPLITUDE_API_KEY` environment variable and `amplitude_events_campaign_id.csv` file.

## 📊 Data Files

### ad_platform_performance.csv

Campaign performance data with the following columns:
- `campaign_id`: Unique campaign identifier
- `platform`: Advertising platform (LinkedIn, Google Ads, Facebook, etc.)
- `date`: Date of the performance record (MM/DD/YYYY)
- `spend`: Campaign spend amount
- `impressions`: Number of ad impressions
- `clicks`: Number of clicks
- `conversions`: Number of conversions

### salesforce_leads.csv

Salesforce leads data with the following columns:
- `lead_id`: Unique lead identifier
- `campaign_id`: Associated campaign ID
- `source`: Lead source
- `created_date`: Lead creation date
- `status`: Lead status (Open, Qualified, Converted, Lost)
- `value`: Lead value
- `industry`: Industry classification
- `Last Name`: Lead's last name
- `Company`: Company name

### amplitude_events_campaign_id.csv

Amplitude event data with the following columns:
- `campaign_id`: Campaign identifier
- `event_type`: Type of event
- `page_views`: Number of page views
- `session_duration`: Session duration in seconds
- `bounce_rate`: Bounce rate (0-1)
- `conversion_events`: Number of conversion events
- `date`: Event date

## 📜 Scripts

### campaign_analysis.py

Main analysis script that performs:
- **Weekly Reporting**: Aggregates daily data into weekly summaries
- **Anomaly Detection**: Identifies outliers using Z-score (threshold=3.0) and IQR methods
- **Performance Metrics**: Calculates CTR, CPC, CPA, conversion rates
- **Campaign Summary**: Generates summary statistics by campaign and platform
- **Leads Integration**: Merges Salesforce leads with campaign performance

**Key Classes**:
- `CampaignAnalyzer`: Main analysis class with methods for reporting and anomaly detection

### ga4_synthetic_events.py

Generates synthetic campaign engagement events and sends them to GA4 using the Measurement Protocol API.

**Features**:
- Random event generation for testing
- Rate limiting to avoid API throttling
- Error handling and status reporting

### amplitude_import_campaign_id.py

Imports campaign events from CSV to Amplitude using the HTTP API.

**Features**:
- Batch event upload
- Automatic date format parsing
- Error handling for malformed data

## 📤 Output Files

The main analysis script generates the following output files:

1. **weekly_report.csv**: Weekly aggregated performance metrics
2. **anomalies_zscore.csv**: Anomalies detected using Z-score method
3. **anomalies_iqr.csv**: Anomalies detected using IQR method
4. **campaign_summary.csv**: Summary statistics by campaign and platform
5. **integrated_campaign_analysis.csv**: Combined performance and leads analysis (if leads data available)

## ⚙️ Configuration

### Environment Variables

For GA4 and Amplitude scripts, set the following environment variables:

```bash
# GA4 Configuration
export GA4_MEASUREMENT_ID='G-XXXXXXXXXX'
export GA4_API_SECRET='your-api-secret'

# Amplitude Configuration
export AMPLITUDE_API_KEY='your-api-key'
```

### Anomaly Detection Parameters

In `campaign_analysis.py`, you can adjust anomaly detection parameters:

```python
# Z-score method (default threshold: 3.0)
anomalies_zscore = analyzer.detect_anomalies(method='zscore', threshold=3.0)

# IQR method (uses 1.5 * IQR rule)
anomalies_iqr = analyzer.detect_anomalies(method='iqr')
```

## 🔍 Anomaly Detection Methods

### Z-Score Method

Identifies data points that are more than N standard deviations away from the mean:
- **Default threshold**: 3.0 (detects values beyond 3 standard deviations)
- **Best for**: Normally distributed data
- **Sensitivity**: Adjustable via threshold parameter

### IQR (Interquartile Range) Method

Uses the 1.5 * IQR rule to identify outliers:
- **Lower bound**: Q1 - 1.5 * IQR
- **Upper bound**: Q3 + 1.5 * IQR
- **Best for**: Non-normal distributions
- **Sensitivity**: Fixed (1.5 * IQR rule)

Both methods are applied to the following metrics:
- Spend
- Impressions
- Clicks
- Conversions
- CTR (Click-Through Rate)
- CPC (Cost Per Click)
- CPA (Cost Per Acquisition)

## 📈 Performance Metrics

The analysis calculates the following metrics:

- **CTR (Click-Through Rate)**: `(clicks / impressions) * 100`
- **CPC (Cost Per Click)**: `spend / clicks`
- **CPA (Cost Per Acquisition)**: `spend / conversions`
- **Conversion Rate**: `(conversions / clicks) * 100`
- **ROAS (Return on Ad Spend)**: `total_value / spend` (when leads data available)

## 🛠️ Troubleshooting

### Common Issues

1. **File Not Found Error**
   - Ensure CSV files are in the same directory as the scripts
   - Check file names match exactly (case-sensitive)

2. **Date Parsing Errors**
   - Ensure dates are in MM/DD/YYYY format
   - Check for missing or invalid date values

3. **API Errors (GA4/Amplitude)**
   - Verify environment variables are set correctly
   - Check API credentials are valid
   - Ensure network connectivity

4. **Division by Zero Warnings**
   - Some metrics may show NaN for campaigns with zero clicks/conversions
   - This is expected behavior and handled automatically

## 📝 Example Output

```
============================================================
CAMPAIGN PERFORMANCE ANALYSIS
Weekly Reporting and Anomaly Detection
============================================================
Loading campaign performance data...
Loaded 1121 records
Date range: 2024-04-01 to 2024-05-26

============================================================
GENERATING WEEKLY REPORT
============================================================

Weekly report saved to: weekly_report.csv
Total weeks analyzed: 8
Total campaigns: 20

============================================================
DETECTING ANOMALIES
============================================================

Detected 45 anomalies using zscore method
Detected 38 anomalies using iqr method
```

## 🙏 Acknowledgments

- Data sources: Synthetic campaign performance and Salesforce leads data
- Analytics platforms: Google Analytics 4, Amplitude
- Python libraries: pandas, numpy, requests
