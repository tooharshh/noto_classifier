#!/usr/bin/env python3
"""
Notification Data Cleaning and Filtering Script
===============================================

This script processes notification data from CSV files to prepare clean datasets 
for ML model training, specifically for notification importance classification.

FILTERING STRATEGY:
1. Remove incomplete records (only app_label, missing both title and text)
2. Exclude 41 apps categorized as:
   - System/utility apps (Settings, Clock, Battery, Calendar, etc.)
   - Development tools (Termux, Package installer, etc.) 
   - Motorola-specific apps (Moto, Moto Widget, etc.)
   - Apps needing better notification data (Instagram, Snapchat, WhatsApp, Telegram)

EXCLUDED APPS (41 total):
System & Utilities: Syncthing-Fork, Settings, Clock, Battery, Phone, F-Droid,
Nidhanam, Maps, Google Play Store, YouTube Music, Calendar, Adaptive volume, 
Android System Intelligence, AppBooster, Authy, Bluetooth, Briar Mailbox,
Digital Wellbeing, Drive, Emergency SOS, Google Play services, Keep Notes,
Link to Windows, Netflix, Network manager, Outlook, Package installer,
Permission controller, Phone services, Software update, Spotify, Termux, Weather

Motorola Apps: Moto Actions & Gestures, Moto, Moto App Manager, Moto Widget,
Motorola software update

Social Apps (need better data): Instagram, Snapchat, WhatsApp, Telegram
Test/Invalid Data: dataset_892EC0AF_20250623, ClickUp

OUTPUT: Clean CSV with app_label, title, text columns for ML training
"""

import pandas as pd
import csv
import os

def clean_and_filter_notifications(input_file, output_file):
    """
    Clean and filter notification data from CSV file.
    Removes records that have only app_label but missing both title and text.
    
    Args:
        input_file (str): Path to input CSV file
        output_file (str): Path to output CSV file  
    """
    
    print(f"{'='*70}")
    print("NOTIFICATION DATA CLEANING AND FILTERING")
    print(f"{'='*70}")
    print(f"Input file: {input_file}")
    print(f"Output file: {output_file}")
    print(f"Working directory: {os.getcwd()}")
    print(f"Filter: Remove incomplete records + exclude 41 specified apps")
    print()

    # Step 1: Read CSV with error handling
    print("📖 STEP 1: Reading CSV data...")
    try:
        # Try reading with pandas first
        df = pd.read_csv(input_file, on_bad_lines='skip', low_memory=False)
        print(f"✅ Successfully loaded {len(df):,} rows and {len(df.columns)} columns")
        
    except Exception as e:
        print(f"❌ Error reading with pandas: {e}")
        print("🔄 Trying alternative approach...")
        
        # Alternative: read line by line to handle malformed rows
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
        print(f"✅ Successfully loaded {len(df):,} rows and {len(df.columns)} columns")
    
    # Step 2: Check required columns exist
    print("\n🔍 STEP 2: Checking required columns...")
    required_columns = ['app_label', 'title', 'text']
    available_columns = df.columns.tolist()
    
    print(f"Available columns ({len(available_columns)} total): {available_columns[:10]}...")
    
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        print(f"❌ Error: Missing required columns: {missing_columns}")
        return False
    
    print(f"✅ Found all required columns: {required_columns}")
    
    # Step 3: Extract required columns
    print(f"\n✂️ STEP 3: Extracting required columns...")
    cleaned_df = df[required_columns].copy()
    
    print(f"Original shape: {df.shape}")
    print(f"After extraction: {cleaned_df.shape}")
    
    # Remove completely empty rows and clean up data
    initial_count = len(cleaned_df)
    
    # Drop rows that are completely null
    cleaned_df = cleaned_df.dropna(how='all')
    
    # Clean up whitespace and remove invisible Unicode characters
    for col in required_columns:
        cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
        # Remove invisible Unicode characters and control characters
        cleaned_df[col] = cleaned_df[col].str.replace(r'[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\u202c\u202d]', '', regex=True)
        # Replace 'nan' string with empty string
        cleaned_df[col] = cleaned_df[col].replace('nan', '')
    
    # Remove rows where all three fields are empty after cleaning
    cleaned_df = cleaned_df[~((cleaned_df['app_label'] == '') & 
                              (cleaned_df['title'] == '') & 
                              (cleaned_df['text'] == ''))]
    
    # Remove rows with just Unicode directional marks or invisible characters
    cleaned_df = cleaned_df[~cleaned_df['app_label'].str.match(r'^[\s\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\u202c\u202d]*$', na=False)]
    
    empty_removed = initial_count - len(cleaned_df)
    if empty_removed > 0:
        print(f"🗑️ Removed {empty_removed:,} empty/invalid rows")
    
    # Step 4: Show data quality before filtering
    print(f"\n📊 Data quality overview (before filtering):")
    for col in required_columns:
        non_null_count = cleaned_df[col].notna().sum()
        non_empty_count = (cleaned_df[col].notna() & (cleaned_df[col] != '')).sum()
        print(f"  {col}: {non_empty_count:,} non-empty ({non_empty_count/len(cleaned_df)*100:.1f}%)")
    
    # Step 5: Filter out incomplete records and exclude specified apps
    print(f"\n🚫 STEP 4: Filtering out incomplete records and excluded apps...")
    
    # Define apps to exclude - comprehensive list for ML training data preparation
    # System & Utility Apps
    excluded_apps = [
        'Syncthing-Fork', 'Settings', 'Clock', 'Battery', 'Phone', 'F-Droid',
        'Nidhanam', 'Maps', 'Google Play Store', 'YouTube Music', 'Calendar',
        'Moto Actions & Gestures', 'Adaptive volume', 'Android System Intelligence',
        'AppBooster', 'Authy', 'Bluetooth', 'Briar Mailbox', 'ClickUp',
        'Digital Wellbeing', 'Drive', 'Emergency SOS', 'Google Play services',
        'Instagram',  # Need better notification data
        'Keep Notes', 'Link to Windows', 'Moto', 'Moto App Manager',
        'Moto Widget', 'Motorola software update', 'Netflix', 'Network manager',
        'Outlook', 'Package installer', 'Permission controller', 'Phone services',
        'Snapchat',  # Need better notification data
        'Software update', 'Spotify', 'Telegram',  # Need better notification data
        'Termux', 'Weather',
        'WhatsApp',  # Need better notification data
        'dataset_892EC0AF_20250623'  # Invalid/test data
    ]
    
    # Note: Instagram, Snapchat, WhatsApp, Telegram marked for finding better notification data
    
    # Count records that have only app_label but missing both title and text
    incomplete_records = cleaned_df[
        (cleaned_df['app_label'] != '') & 
        (cleaned_df['title'] == '') & 
        (cleaned_df['text'] == '')
    ]
    
    print(f"Records with only app_label (no title or text): {len(incomplete_records):,}")
    
    # Count excluded app records
    excluded_counts = {}
    total_excluded = 0
    for app in excluded_apps:
        count = len(cleaned_df[cleaned_df['app_label'] == app])
        excluded_counts[app] = count
        total_excluded += count
        if count > 0:
            print(f"{app} records: {count:,}")
    
    print(f"Total excluded app records: {total_excluded:,}")
    
    # Show breakdown by app_label for incomplete records
    if len(incomplete_records) > 0:
        print("\nIncomplete records by app:")
        incomplete_counts = incomplete_records['app_label'].value_counts().head(10)
        for app, count in incomplete_counts.items():
            print(f"  ❌ {app}: {count:,} incomplete notifications")
    
    # Apply filter - remove incomplete records AND all excluded apps
    pre_filter_count = len(cleaned_df)
    filtered_df = cleaned_df[~(
        # Remove incomplete records (only app_label, no title/text)
        ((cleaned_df['app_label'] != '') & 
         (cleaned_df['title'] == '') & 
         (cleaned_df['text'] == '')) |
        # Remove all excluded apps
        (cleaned_df['app_label'].isin(excluded_apps))
    )].copy()
    
    removed_count = pre_filter_count - len(filtered_df)
    
    print(f"\n📈 Filtering results:")
    print(f"  Rows before filtering: {pre_filter_count:,}")
    print(f"  Incomplete + excluded app records removed: {removed_count:,}")
    print(f"  Rows remaining: {len(filtered_df):,}")
    print(f"  Percentage removed: {(removed_count/pre_filter_count)*100:.1f}%")

    # Step 5: Final dataset statistics
    print(f"\n📊 FINAL DATASET STATISTICS:")
    print(f"Final shape: {filtered_df.shape}")
    print(f"Unique apps: {filtered_df['app_label'].nunique()}")
    
    # Data quality after filtering
    print(f"\nData quality (after filtering):")
    for col in required_columns:
        non_null_count = filtered_df[col].notna().sum()
        non_empty_count = (filtered_df[col].notna() & (filtered_df[col] != '')).sum()
        print(f"  {col}: {non_empty_count:,} non-empty ({non_empty_count/len(filtered_df)*100:.1f}%)")
    
    # Show top 15 apps in final dataset
    print(f"\n🏆 Top 15 apps in final dataset:")
    top_apps = filtered_df['app_label'].value_counts().head(15)
    for i, (app, count) in enumerate(top_apps.items(), 1):
        percentage = count/len(filtered_df)*100
        print(f"  {i:2d}. {app}: {count:,} notifications ({percentage:.1f}%)")
    
    # Step 7: Save cleaned and filtered data
    print(f"\n💾 STEP 5: Saving cleaned data...")
    try:
        # Reset index to ensure clean row numbering
        filtered_df = filtered_df.reset_index(drop=True)
        
        # Final cleanup before saving
        for col in required_columns:
            filtered_df[col] = filtered_df[col].astype(str).str.strip()
            filtered_df[col] = filtered_df[col].replace('nan', '')
            # Ensure no None values
            filtered_df[col] = filtered_df[col].fillna('')
        
        # Save with explicit encoding to handle any remaining special characters
        filtered_df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"✅ Data saved successfully to: {output_file}")
        
        # Validate the saved file
        try:
            validation_df = pd.read_csv(output_file)
            if len(validation_df) == len(filtered_df):
                print(f"✅ File validation successful: {len(validation_df):,} rows saved correctly")
            else:
                print(f"⚠️ Warning: Expected {len(filtered_df)} rows, but saved file has {len(validation_df)} rows")
        except Exception as e:
            print(f"⚠️ Could not validate saved file: {e}")
        
        # File size comparison
        if os.path.exists(input_file):
            original_size = os.path.getsize(input_file) / (1024 * 1024)  # MB
            final_size = os.path.getsize(output_file) / (1024 * 1024)  # MB
            reduction = ((original_size - final_size) / original_size * 100)
            
            print(f"📏 File sizes:")
            print(f"  Original: {original_size:.2f} MB")
            print(f"  Final: {final_size:.2f} MB")  
            print(f"  Reduction: {reduction:.1f}%")
        
        # Show sample of final data (truncated for display)
        print(f"\n📋 Sample of final dataset:")
        sample_df = filtered_df.head(5).copy()
        for col in ['app_label', 'title', 'text']:
            sample_df[col] = sample_df[col].astype(str).apply(lambda x: x[:40] + '...' if len(x) > 40 else x)
        print(sample_df.to_string(index=False))
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return False

if __name__ == "__main__":
    # Configuration
    input_file = "notifications_rows.csv"
    output_file = "cleaned_filtered_notifications.csv"
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"❌ Error: Input file '{input_file}' not found!")
        print(f"Please ensure the file exists at: {os.path.abspath(input_file)}")
    else:
        # Process the data
        success = clean_and_filter_notifications(input_file, output_file)
        
        if success:
            print(f"\n{'='*70}")
            print("🎉 PROCESSING COMPLETED SUCCESSFULLY!")
            print(f"{'='*70}")
            print(f"✅ Extracted columns: app_label, title, text")
            print(f"✅ Removed incomplete records + excluded specified apps")
            print(f"✅ Final dataset: {output_file}")
            print(f"✅ Ready for notification importance classification training!")
            print(f"{'='*70}")
        else:
            print(f"\n❌ Processing failed. Please check error messages above.")
