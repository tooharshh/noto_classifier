#!/usr/bin/env python3
"""
App Name Extractor
==================

This script extracts and analyzes all unique app names from the cleaned notification dataset.
It provides comprehensive statistics about the apps and their notification counts.

Usage:
    python scripts/get_app_names.py

Output:
    - Complete list of unique apps
    - App statistics (count, percentage)
    - Exports to CSV for further analysis
"""

import pandas as pd
import os
from collections import Counter

def analyze_app_names(input_file="data/cleaned_filtered_notifications.csv", 
                     output_file="data/unique_apps_analysis.csv"):
    """
    Extract and analyze all unique app names from the notification dataset.
    
    Args:
        input_file (str): Path to the cleaned notifications CSV
        output_file (str): Path to save the app analysis CSV
    """
    
    print(f"📱 APP NAME ANALYZER")
    print(f"{'='*50}")
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"❌ Error: Input file not found at {input_file}")
        print(f"Please ensure the cleaned notifications file exists.")
        return False
    
    # Load the data
    print(f"📂 Loading data from: {input_file}")
    try:
        # Try reading with error handling for malformed lines
        df = pd.read_csv(input_file, on_bad_lines='skip', low_memory=False)
        print(f"✅ Loaded {len(df):,} notifications")
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        print("🔄 Trying alternative approach...")
        
        # Alternative: read line by line to handle malformed rows
        import csv
        cleaned_rows = []
        header = None
        skipped_lines = 0
        
        with open(input_file, 'r', encoding='utf-8', errors='ignore') as file:
            csv_reader = csv.reader(file)
            
            for line_num, row in enumerate(csv_reader):
                if line_num == 0:
                    header = row
                    continue
                
                # Skip rows with wrong number of columns
                if len(row) != len(header):
                    skipped_lines += 1
                    continue
                
                cleaned_rows.append(row)
        
        if skipped_lines > 0:
            print(f"⚠️ Skipped {skipped_lines} malformed lines")
            
        df = pd.DataFrame(cleaned_rows, columns=header)
        print(f"✅ Successfully loaded {len(df):,} notifications")
    
    # Check if app_label column exists
    if 'app_label' not in df.columns:
        print(f"❌ Error: 'app_label' column not found in the dataset")
        print(f"Available columns: {list(df.columns)}")
        return False
    
    # Get unique apps and their counts
    print(f"\n🔍 ANALYZING UNIQUE APPS...")
    app_counts = df['app_label'].value_counts()
    unique_apps = app_counts.index.tolist()
    total_notifications = len(df)
    
    print(f"📊 SUMMARY STATISTICS:")
    print(f"   Total unique apps: {len(unique_apps)}")
    print(f"   Total notifications: {total_notifications:,}")
    print(f"   Average notifications per app: {total_notifications/len(unique_apps):.1f}")
    
    # Calculate percentages
    app_percentages = (app_counts / total_notifications * 100).round(2)
    
    # Create detailed analysis dataframe
    app_analysis = pd.DataFrame({
        'app_name': app_counts.index,
        'notification_count': app_counts.values,
        'percentage': app_percentages.values
    })
    
    # Add cumulative percentage
    app_analysis['cumulative_percentage'] = app_analysis['percentage'].cumsum()
    
    # Print top 20 apps
    print(f"\n🏆 TOP 20 APPS BY NOTIFICATION COUNT:")
    print(f"{'Rank':<4} {'App Name':<25} {'Count':<8} {'%':<6} {'Cumulative %':<12}")
    print(f"{'-'*60}")
    
    for i, (idx, row) in enumerate(app_analysis.head(20).iterrows(), 1):
        print(f"{i:<4} {row['app_name']:<25} {row['notification_count']:<8} {row['percentage']:<6.1f}% {row['cumulative_percentage']:<12.1f}%")
    
    # Show apps with very few notifications (potential outliers)
    low_count_apps = app_analysis[app_analysis['notification_count'] <= 5]
    if len(low_count_apps) > 0:
        print(f"\n⚠️  APPS WITH ≤5 NOTIFICATIONS (potential outliers):")
        print(f"   Count: {len(low_count_apps)} apps")
        print(f"   Apps: {', '.join(low_count_apps['app_name'].head(10).tolist())}")
        if len(low_count_apps) > 10:
            print(f"   ... and {len(low_count_apps) - 10} more")
    
    # Show distribution analysis
    print(f"\n📈 DISTRIBUTION ANALYSIS:")
    quartiles = app_analysis['notification_count'].quantile([0.25, 0.5, 0.75])
    print(f"   25th percentile: {quartiles[0.25]:.0f} notifications")
    print(f"   Median (50th): {quartiles[0.5]:.0f} notifications")
    print(f"   75th percentile: {quartiles[0.75]:.0f} notifications")
    print(f"   Maximum: {app_analysis['notification_count'].max():,} notifications")
    print(f"   Minimum: {app_analysis['notification_count'].min()} notifications")
    
    # Concentration analysis
    top_5_percentage = app_analysis.head(5)['percentage'].sum()
    top_10_percentage = app_analysis.head(10)['percentage'].sum()
    print(f"\n🎯 CONCENTRATION ANALYSIS:")
    print(f"   Top 5 apps account for: {top_5_percentage:.1f}% of all notifications")
    print(f"   Top 10 apps account for: {top_10_percentage:.1f}% of all notifications")
    
    # Save detailed analysis to CSV
    try:
        app_analysis.to_csv(output_file, index=False)
        print(f"\n💾 SAVED DETAILED ANALYSIS:")
        print(f"   File: {output_file}")
        print(f"   Contains: {len(app_analysis)} apps with counts and percentages")
    except Exception as e:
        print(f"❌ Error saving analysis: {e}")
    
    # Create a simple unique apps list
    unique_apps_file = "data/unique_app_names.txt"
    try:
        with open(unique_apps_file, 'w', encoding='utf-8') as f:
            for app in sorted(unique_apps):
                f.write(f"{app}\n")
        print(f"   Simple list: {unique_apps_file}")
        print(f"   Contains: {len(unique_apps)} unique app names (alphabetically sorted)")
    except Exception as e:
        print(f"⚠️ Could not save simple list: {e}")
    
    # Show complete alphabetical list
    print(f"\n📝 COMPLETE LIST OF UNIQUE APPS (Alphabetical):")
    print(f"{'='*60}")
    
    sorted_apps = sorted(unique_apps)
    for i, app in enumerate(sorted_apps, 1):
        count = app_counts[app]
        print(f"{i:2d}. {app:<30} ({count:,} notifications)")
    
    print(f"\n{'='*60}")
    print(f"✅ ANALYSIS COMPLETE!")
    print(f"📊 Found {len(unique_apps)} unique apps in {total_notifications:,} notifications")
    
    return True

def main():
    """Main function"""
    print("Starting app name analysis...")
    success = analyze_app_names()
    
    if success:
        print("\n🎉 App analysis completed successfully!")
        print("\nFiles created:")
        print("  - data/unique_apps_analysis.csv (detailed analysis)")
        print("  - data/unique_app_names.txt (simple list)")
    else:
        print("\n❌ App analysis failed. Please check the error messages above.")

if __name__ == "__main__":
    main()
