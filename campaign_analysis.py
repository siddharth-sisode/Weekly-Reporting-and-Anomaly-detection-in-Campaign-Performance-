"""
Weekly Reporting and Anomaly Detection in Campaign Performance

This script performs comprehensive analysis of campaign performance data including:
- Weekly aggregated reports by campaign and platform
- Anomaly detection using statistical methods (Z-score and IQR)
- Performance metrics calculation (CTR, CPC, CPA, ROAS)
- Integration with Salesforce leads data for conversion analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
import os
from pathlib import Path

warnings.filterwarnings('ignore')


class CampaignAnalyzer:
    """Main class for campaign performance analysis and anomaly detection."""
    
    def __init__(self, performance_file, leads_file=None):
        """
        Initialize the CampaignAnalyzer.
        
        Args:
            performance_file (str): Path to the campaign performance CSV file
            leads_file (str, optional): Path to the Salesforce leads CSV file
        """
        self.performance_file = performance_file
        self.leads_file = leads_file
        self.df_performance = None
        self.df_leads = None
        
    def load_data(self):
        """Load and preprocess campaign performance and leads data."""
        print("Loading campaign performance data...")
        
        # Load performance data
        self.df_performance = pd.read_csv(self.performance_file)
        
        # Convert date column to datetime
        self.df_performance['date'] = pd.to_datetime(
            self.df_performance['date'], 
            format='%m/%d/%Y',
            errors='coerce'
        )
        
        # Calculate derived metrics
        self.df_performance['ctr'] = (
            self.df_performance['clicks'] / self.df_performance['impressions'] * 100
        ).round(2)
        self.df_performance['cpc'] = (
            self.df_performance['spend'] / self.df_performance['clicks']
        ).round(2)
        self.df_performance['cpa'] = (
            self.df_performance['spend'] / self.df_performance['conversions']
        ).round(2)
        self.df_performance['conversion_rate'] = (
            self.df_performance['conversions'] / self.df_performance['clicks'] * 100
        ).round(2)
        
        # Replace infinite values with NaN
        self.df_performance = self.df_performance.replace([np.inf, -np.inf], np.nan)
        
        print(f"Loaded {len(self.df_performance)} records")
        print(f"Date range: {self.df_performance['date'].min()} to {self.df_performance['date'].max()}")
        
        # Load leads data if provided
        if self.leads_file and os.path.exists(self.leads_file):
            print("\nLoading Salesforce leads data...")
            self.df_leads = pd.read_csv(self.leads_file)
            self.df_leads['created_date'] = pd.to_datetime(
                self.df_leads['created_date'], 
                format='%m/%d/%Y',
                errors='coerce'
            )
            print(f"Loaded {len(self.df_leads)} leads")
        else:
            print("\nNo leads file provided, skipping leads analysis")
    
    def generate_weekly_report(self, output_file=None):
        """
        Generate weekly aggregated performance report.
        
        Args:
            output_file (str, optional): Path to save the weekly report CSV. 
                                        If None, saves to 'Output files/weekly_report.csv'
        """
        if output_file is None:
            output_file = 'weekly_report.csv'
        print("\n" + "="*60)
        print("GENERATING WEEKLY REPORT")
        print("="*60)
        
        # Add week column
        self.df_performance['week'] = self.df_performance['date'].dt.to_period('W')
        self.df_performance['week_start'] = self.df_performance['date'].dt.to_period('W').dt.start_time
        
        # Group by week, campaign, and platform
        weekly_summary = self.df_performance.groupby(
            ['week_start', 'campaign_id', 'platform']
        ).agg({
            'spend': 'sum',
            'impressions': 'sum',
            'clicks': 'sum',
            'conversions': 'sum',
            'ctr': 'mean',
            'cpc': 'mean',
            'cpa': 'mean',
            'conversion_rate': 'mean'
        }).reset_index()
        
        # Calculate weekly totals
        weekly_totals = self.df_performance.groupby('week_start').agg({
            'spend': 'sum',
            'impressions': 'sum',
            'clicks': 'sum',
            'conversions': 'sum'
        }).reset_index()
        weekly_totals['campaign_id'] = 'ALL_CAMPAIGNS'
        weekly_totals['platform'] = 'ALL_PLATFORMS'
        weekly_totals['ctr'] = (
            weekly_totals['clicks'] / weekly_totals['impressions'] * 100
        ).round(2)
        weekly_totals['cpc'] = (
            weekly_totals['spend'] / weekly_totals['clicks']
        ).round(2)
        weekly_totals['cpa'] = (
            weekly_totals['spend'] / weekly_totals['conversions']
        ).round(2)
        weekly_totals['conversion_rate'] = (
            weekly_totals['conversions'] / weekly_totals['clicks'] * 100
        ).round(2)
        
        # Combine summaries
        weekly_report = pd.concat([weekly_summary, weekly_totals], ignore_index=True)
        weekly_report = weekly_report.sort_values(['week_start', 'campaign_id', 'platform'])
        
        # Save to CSV
        weekly_report.to_csv(output_file, index=False)
        print(f"\nWeekly report saved to: {output_file}")
        print(f"Total weeks analyzed: {weekly_report['week_start'].nunique()}")
        print(f"Total campaigns: {weekly_report['campaign_id'].nunique()}")
        
        # Display summary statistics
        print("\n--- Weekly Report Summary ---")
        print(weekly_report.groupby('week_start').agg({
            'spend': 'sum',
            'conversions': 'sum',
            'ctr': 'mean'
        }).round(2))
        
        return weekly_report
    
    def detect_anomalies(self, method='zscore', threshold=3.0, output_dir=None):
        """
        Detect anomalies in campaign performance metrics.
        
        Args:
            method (str): Method to use ('zscore' or 'iqr')
            threshold (float): Threshold for z-score method (default: 3.0)
            output_dir (str, optional): Directory to save output file. If None, saves to current directory.
        
        Returns:
            pd.DataFrame: DataFrame containing detected anomalies
        """
        print("\n" + "="*60)
        print("DETECTING ANOMALIES")
        print("="*60)
        
        anomalies = []
        metrics = ['spend', 'impressions', 'clicks', 'conversions', 'ctr', 'cpc', 'cpa']
        
        for campaign_id in self.df_performance['campaign_id'].unique():
            campaign_data = self.df_performance[
                self.df_performance['campaign_id'] == campaign_id
            ].copy()
            
            for metric in metrics:
                if metric not in campaign_data.columns:
                    continue
                    
                values = campaign_data[metric].dropna()
                
                if len(values) < 3:  # Need at least 3 data points
                    continue
                
                if method == 'zscore':
                    mean = values.mean()
                    std = values.std()
                    if std == 0:
                        continue
                    z_scores = np.abs((values - mean) / std)
                    anomaly_mask = z_scores > threshold
                    
                elif method == 'iqr':
                    Q1 = values.quantile(0.25)
                    Q3 = values.quantile(0.75)
                    IQR = Q3 - Q1
                    if IQR == 0:
                        continue
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    anomaly_mask = (values < lower_bound) | (values > upper_bound)
                
                else:
                    raise ValueError(f"Unknown method: {method}")
                
                if anomaly_mask.any():
                    anomaly_data = campaign_data[anomaly_mask].copy()
                    anomaly_data['anomaly_metric'] = metric
                    anomaly_data['anomaly_value'] = anomaly_data[metric]
                    anomaly_data['z_score'] = z_scores[anomaly_mask] if method == 'zscore' else None
                    anomalies.append(anomaly_data[['date', 'campaign_id', 'platform', 
                                                   'anomaly_metric', 'anomaly_value', 
                                                   'spend', 'impressions', 'clicks', 
                                                   'conversions', 'ctr', 'cpc', 'cpa']])
        
        if anomalies:
            anomalies_df = pd.concat(anomalies, ignore_index=True)
            anomalies_df = anomalies_df.sort_values(['date', 'campaign_id'])
            
            print(f"\nDetected {len(anomalies_df)} anomalies using {method} method")
            print("\n--- Top Anomalies ---")
            print(anomalies_df.head(10).to_string(index=False))
            
            # Save anomalies to CSV
            if output_dir:
                anomalies_file = Path(output_dir) / f'anomalies_{method}.csv'
            else:
                anomalies_file = f'anomalies_{method}.csv'
            anomalies_df.to_csv(anomalies_file, index=False)
            print(f"\nAnomalies saved to: {anomalies_file}")
            
            return anomalies_df
        else:
            print("\nNo anomalies detected")
            return pd.DataFrame()
    
    def generate_campaign_summary(self, output_file=None):
        """
        Generate summary statistics by campaign and platform.
        
        Args:
            output_file (str, optional): Path to save the summary CSV. 
                                        If None, saves to 'campaign_summary.csv'
        """
        if output_file is None:
            output_file = 'campaign_summary.csv'
        print("\n" + "="*60)
        print("CAMPAIGN SUMMARY")
        print("="*60)
        
        summary = self.df_performance.groupby(['campaign_id', 'platform']).agg({
            'spend': ['sum', 'mean'],
            'impressions': 'sum',
            'clicks': 'sum',
            'conversions': 'sum',
            'ctr': 'mean',
            'cpc': 'mean',
            'cpa': 'mean',
            'conversion_rate': 'mean'
        }).round(2)
        
        summary.columns = ['_'.join(col).strip() for col in summary.columns.values]
        summary = summary.reset_index()
        
        print("\n--- Campaign Performance Summary ---")
        print(summary.to_string(index=False))
        
        # Save summary
        summary.to_csv(output_file, index=False)
        print(f"\nCampaign summary saved to: {output_file}")
        
        return summary
    
    def integrate_leads_analysis(self, output_file=None):
        """
        Integrate Salesforce leads data with campaign performance.
        
        Args:
            output_file (str, optional): Path to save the integrated analysis CSV.
                                        If None, saves to 'integrated_campaign_analysis.csv'
        """
        if output_file is None:
            output_file = 'integrated_campaign_analysis.csv'
        if self.df_leads is None:
            print("\nNo leads data available for integration")
            return None
        
        print("\n" + "="*60)
        print("LEADS INTEGRATION ANALYSIS")
        print("="*60)
        
        # Merge leads with performance data
        leads_summary = self.df_leads.groupby('campaign_id').agg({
            'lead_id': 'count',
            'value': 'sum',
            'status': lambda x: (x == 'Converted').sum()
        }).reset_index()
        leads_summary.columns = ['campaign_id', 'total_leads', 'total_value', 'converted_leads']
        
        # Merge with performance data
        performance_summary = self.df_performance.groupby('campaign_id').agg({
            'spend': 'sum',
            'conversions': 'sum'
        }).reset_index()
        
        integrated = pd.merge(performance_summary, leads_summary, on='campaign_id', how='outer')
        integrated['roas'] = (integrated['total_value'] / integrated['spend']).round(2)
        integrated['lead_conversion_rate'] = (
            integrated['converted_leads'] / integrated['total_leads'] * 100
        ).round(2)
        
        print("\n--- Integrated Campaign Performance ---")
        print(integrated.to_string(index=False))
        
        integrated.to_csv(output_file, index=False)
        print(f"\nIntegrated analysis saved to: {output_file}")
        
        return integrated


def main():
    """Main execution function."""
    print("="*60)
    print("CAMPAIGN PERFORMANCE ANALYSIS")
    print("Weekly Reporting and Anomaly Detection")
    print("="*60)
    
    # Initialize paths
    base_path = Path(__file__).parent.parent  # Go up to project root
    input_data_dir = base_path / 'Input Data'
    output_data_dir = base_path / 'Output files'
    
    # Create output directory if it doesn't exist
    output_data_dir.mkdir(exist_ok=True)
    
    performance_file = input_data_dir / 'ad_platform_performance.csv'
    leads_file = input_data_dir / 'salesforce_leads.csv'
    
    # Check if files exist
    if not performance_file.exists():
        print(f"Error: Performance file not found: {performance_file}")
        return
    
    # Initialize analyzer
    analyzer = CampaignAnalyzer(
        performance_file=str(performance_file),
        leads_file=str(leads_file) if leads_file.exists() else None
    )
    
    # Load data
    analyzer.load_data()
    
    # Generate weekly report (save to output directory)
    weekly_report_file = output_data_dir / 'weekly_report.csv'
    weekly_report = analyzer.generate_weekly_report(output_file=str(weekly_report_file))
    
    # Detect anomalies using both methods (save to output directory)
    anomalies_zscore_file = output_data_dir / 'anomalies_zscore.csv'
    anomalies_iqr_file = output_data_dir / 'anomalies_iqr.csv'
    anomalies_zscore = analyzer.detect_anomalies(method='zscore', threshold=3.0, output_dir=str(output_data_dir))
    anomalies_iqr = analyzer.detect_anomalies(method='iqr', output_dir=str(output_data_dir))
    
    # Generate campaign summary (save to output directory)
    campaign_summary_file = output_data_dir / 'campaign_summary.csv'
    campaign_summary = analyzer.generate_campaign_summary(output_file=str(campaign_summary_file))
    
    # Integrate leads analysis if available (save to output directory)
    if analyzer.df_leads is not None:
        integrated_file = output_data_dir / 'integrated_campaign_analysis.csv'
        integrated_analysis = analyzer.integrate_leads_analysis(output_file=str(integrated_file))
    
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)
    print(f"\nGenerated files (saved to: {output_data_dir}):")
    print("  - weekly_report.csv")
    print("  - anomalies_zscore.csv")
    print("  - anomalies_iqr.csv")
    print("  - campaign_summary.csv")
    if analyzer.df_leads is not None:
        print("  - integrated_campaign_analysis.csv")


if __name__ == "__main__":
    main()

