#!/usr/bin/env python3
"""
Interactive Notification Labeling Tool
======================================

This script provides an interactive interface for labeling notification data
for the notification classifier model. It supports:
- Sequential labeling with progress tracking
- Resume labeling from where you left off
- Validation and statistics
- Export labeled data for model training

Usage:
    python scripts/label_notifications.py

Controls:
    - Enter 'p' or '1' for Pass (Important)
    - Enter 'n' or '2' for Neutral (Medium priority) 
    - Enter 'r' or '3' for Reject (Low priority/spam)
    - Enter 's' to skip current notification
    - Enter 'u' to undo last label
    - Enter 'q' to quit and save progress
    - Enter 'stats' to see current statistics
"""

import pandas as pd
import os
import json
from datetime import datetime
import random
from collections import defaultdict

class NotificationLabeler:
    def __init__(self, data_path="data/cleaned_filtered_notifications.csv", 
                 output_path="data/labeled_notifications.csv",
                 progress_path="data/labeling_progress.json"):
        self.data_path = data_path
        self.output_path = output_path
        self.progress_path = progress_path
        
        # Load data
        self.df = pd.read_csv(data_path).fillna('')
        
        # --- Improvement: Expanded Label Schema ---
        self.label_columns = ['priority', 'category', 'urgency', 'actionability']
        for col in self.label_columns:
            if col not in self.df.columns:
                self.df[col] = ''
        # --- End Improvement ---
        
        # Load progress if exists
        self.current_index = 0
        self.labeled_count = 0
        self.session_stats = defaultdict(int)
        self.load_progress()
        
        # Create sample for labeling (diverse apps)
        self.create_labeling_sample()
        
    def load_progress(self):
        """Load previous labeling progress"""
        if os.path.exists(self.progress_path):
            try:
                with open(self.progress_path, 'r') as f:
                    progress = json.load(f)
                self.current_index = progress.get('current_index', 0)
                self.labeled_count = progress.get('labeled_count', 0)
                print(f"📂 Resuming from index {self.current_index}, {self.labeled_count} already labeled")
            except Exception as e:
                print(f"⚠️ Could not load progress: {e}")
    
    def save_progress(self):
        """Save current labeling progress"""
        progress = {
            'current_index': self.current_index,
            'labeled_count': self.labeled_count,
            'last_session': datetime.now().isoformat(),
            'session_stats': dict(self.session_stats)
        }
        
        try:
            with open(self.progress_path, 'w') as f:
                json.dump(progress, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save progress: {e}")
    
    def create_labeling_sample(self):
        """Prepare the full dataset for labeling, excluding already labeled items."""
        print("\n🎯 Preparing full dataset for labeling...")

        # --- Improvement: Exclude already labeled notifications ---
        already_labeled_df = pd.DataFrame()
        if os.path.exists(self.output_path):
            print(f"🔍 Found existing labeled file: {self.output_path}")
            try:
                already_labeled_df = pd.read_csv(self.output_path)
                if not already_labeled_df.empty:
                    # Create a unique identifier for matching rows
                    self.df['unique_id'] = self.df['app_label'].astype(str) + self.df['title'].astype(str) + self.df['text'].astype(str)
                    already_labeled_df['unique_id'] = already_labeled_df['app_label'].astype(str) + already_labeled_df['title'].astype(str) + already_labeled_df['text'].astype(str)
                    
                    unlabeled_df = self.df[~self.df['unique_id'].isin(already_labeled_df['unique_id'])].copy()
                    print(f"✅ Found {len(already_labeled_df)} already labeled notifications. Excluding them.")
                    self.df = unlabeled_df.drop(columns=['unique_id'])
            except Exception as e:
                print(f"⚠️ Could not read existing labeled file: {e}")
        # --- End Improvement ---

        # Get app distribution
        app_counts = self.df['app_label'].value_counts()
        print(f"Total apps: {len(app_counts)}")
        print(f"Total notifications to label: {len(self.df)}")
        
        # --- NEW: Use the entire dataset instead of sampling ---
        print("🎯 Using FULL dataset - all notifications will be labeled")
        self.labeling_df = self.df.copy()
        
        # Add label columns if they don't exist
        for col in self.label_columns:
            if col not in self.labeling_df.columns:
                self.labeling_df[col] = ''

        # Shuffle the order for variety
        self.labeling_df = self.labeling_df.sample(frac=1, random_state=42).reset_index(drop=True)
        
        print(f"✅ Ready to label {len(self.labeling_df):,} notifications from {len(app_counts)} apps")
        print(f"📊 Apps represented: {self.labeling_df['app_label'].nunique()}")
        
        # Show top apps for context
        print(f"\n📱 Top 10 apps to label:")
        top_apps = self.labeling_df['app_label'].value_counts().head(10)
        for i, (app, count) in enumerate(top_apps.items(), 1):
            print(f"   {i:2d}. {app}: {count:,} notifications")
    
    def display_notification(self, idx):
        """Display a notification for labeling"""
        row = self.labeling_df.iloc[idx]
        
        print(f"\n{'='*80}")
        print(f"📱 NOTIFICATION {idx + 1}/{len(self.labeling_df)}")
        print(f"{'='*80}")
        print(f"🏷️  App: {row['app_label']}")
        # --- Improvement: Handle 'nan' strings for cleaner display ---
        title = row['title'] if str(row['title']) != 'nan' else '(No Title)'
        text = row['text'] if str(row['text']) != 'nan' else '(No Text)'
        print(f"📰 Title: {title}")
        print(f"💬 Text: {text}")
        # --- End Improvement ---
        
        # Show some context about this app's notifications
        app_total = len(self.df[self.df['app_label'] == row['app_label']])
        print(f"ℹ️  Context: This app has {app_total} total notifications in dataset")
        
        # Show current progress
        progress_pct = ((idx + 1) / len(self.labeling_df)) * 100
        print(f"📈 Progress: {progress_pct:.1f}% ({self.labeled_count} labeled so far)")
    
    def get_input_for_label(self, prompt, options, allow_commands=False):
        """Generic function to get user input for a specific label."""
        command_map = {
            's': 'skip', 'skip': 'skip',
            'u': 'undo', 'undo': 'undo',
            'q': 'quit', 'quit': 'quit',
            'stats': 'stats',
            'back': 'back'
        }
        
        print(f"\n{prompt}")
        for key, desc in options.items():
            print(f"   [{key}] {desc.capitalize()}")
        
        while True:
            user_input = input("👉 Enter choice: ").strip().lower()
            
            if allow_commands and user_input in command_map:
                return command_map[user_input]
            
            if user_input in options:
                return options[user_input]
            
            print("❌ Invalid input. Please choose from the options above.")

    def show_statistics(self):
        """Show current labeling statistics"""
        labeled_mask = self.labeling_df['priority'] != ''
        labeled_data = self.labeling_df[labeled_mask]
        
        print(f"\n📊 LABELING STATISTICS")
        print(f"{'='*50}")
        print(f"Total to label: {len(self.labeling_df)}")
        print(f"Labeled so far: {len(labeled_data)}")
        print(f"Remaining: {len(self.labeling_df) - len(labeled_data)}")
        print(f"Progress: {len(labeled_data)/len(self.labeling_df)*100:.1f}%")
        
        if len(labeled_data) > 0:
            # --- Improvement: Show stats for all labels ---
            for col in self.label_columns:
                if col in labeled_data.columns and labeled_data[col].nunique() > 0:
                    print(f"\n🏷️  {col.capitalize()} Distribution:")
                    label_counts = labeled_data[col].value_counts()
                    for label, count in label_counts.items():
                        pct = count / len(labeled_data) * 100
                        print(f"   {label.capitalize()}: {count} ({pct:.1f}%)")
            # --- End Improvement ---
            
            print(f"\n📱 Top 10 Apps Labeled:")
            app_counts = labeled_data['app_label'].value_counts().head(10)
            for app, count in app_counts.items():
                print(f"   {app}: {count}")
        
        print(f"\n📈 This Session (Priority):")
        for label, count in self.session_stats.items():
            print(f"   {label.capitalize()}: {count}")
    
    def undo_last_label(self):
        """Undo the last labeling action"""
        if self.current_index > 0:
            prev_idx = self.current_index - 1
            prev_priority = self.labeling_df.iloc[prev_idx]['priority']
            
            if prev_priority != '':
                # --- Improvement: Clear all labels for the undone item ---
                for col in self.label_columns:
                    self.labeling_df.iloc[prev_idx, self.labeling_df.columns.get_loc(col)] = ''
                # --- End Improvement ---
                self.current_index = prev_idx
                self.labeled_count -= 1
                
                if prev_priority in self.session_stats:
                    self.session_stats[prev_priority] -= 1
                
                print(f"↩️ Undid all labels for previous notification")
                return True
            else:
                print("⚠️ Previous notification was not labeled")
                return False
        else:
            print("⚠️ No previous notification to undo")
            return False
    
    def save_labeled_data(self):
        """Save the labeled data"""
        try:
            # Save only the labeled notifications
            labeled_mask = self.labeling_df['priority'] != ''
            labeled_data = self.labeling_df[labeled_mask].copy()
            
            if len(labeled_data) > 0:
                # Ensure all label columns are present
                final_columns = ['app_label', 'title', 'text'] + self.label_columns
                labeled_data = labeled_data[final_columns]
                
                labeled_data.to_csv(self.output_path, index=False)
                print(f"💾 Saved {len(labeled_data)} labeled notifications to {self.output_path}")
                
                # Show final statistics
                self.show_statistics()
                
                return True
            else:
                print("⚠️ No labeled data to save")
                return False
                
        except Exception as e:
            print(f"❌ Error saving labeled data: {e}")
            return False
    
    def start_labeling(self):
        """Start the interactive labeling process"""
        print(f"\n🚀 STARTING NOTIFICATION LABELING")
        print(f"{'='*60}")
        print(f"📂 Data file: {self.data_path}")
        print(f"💾 Output file: {self.output_path}")
        print(f"📊 Total notifications to label: {len(self.labeling_df)}")
        print(f"🎯 Starting from index: {self.current_index}")
        
        # Show labeling guidelines
        print(f"\n📋 LABELING GUIDELINES:")
        print(f"   PASS: Time-sensitive, personal, actionable, important")
        print(f"   NEUTRAL: Social media, updates, reminders, moderate value")
        print(f"   REJECT: Spam, promotions, irrelevant, low value")
        
        try:
            while self.current_index < len(self.labeling_df):
                self.display_notification(self.current_index)
                
                # --- New Multi-Labeling Workflow ---
                labels = {}
                current_step = 0
                steps = ['priority', 'category', 'urgency', 'actionability']

                while current_step < len(steps):
                    step = steps[current_step]
                    result = None

                    if step == 'priority':
                        result = self.get_input_for_label(
                            "Step 1: Set Priority",
                            {'p': 'pass', 'n': 'neutral', 'r': 'reject'},
                            allow_commands=True
                        )
                    elif step == 'category':
                        result = self.get_input_for_label(
                            "Step 2: Set Category",
                            {'1': 'social', '2': 'transactional', '3': 'promotional', '4': 'communication', '5': 'system', '6': 'news', '7': 'reminder', '8': 'other', 'back': 'back'}
                        )
                    elif step == 'urgency':
                        result = self.get_input_for_label(
                            "Step 3: Set Urgency",
                            {'h': 'high', 'm': 'medium', 'l': 'low', 'back': 'back'}
                        )
                    elif step == 'actionability':
                        result = self.get_input_for_label(
                            "Step 4: Set Actionability",
                            {'a': 'actionable', 'i': 'informational', 'back': 'back'}
                        )

                    # Handle commands
                    if result in ['quit', 'stats', 'skip', 'undo']:
                        command = result
                        break
                    elif result == 'back':
                        current_step = max(0, current_step - 1)
                        continue
                    else:
                        labels[step] = result
                        current_step += 1
                else:
                    command = None

                if command == 'quit':
                    print("\n👋 Quitting and saving progress...")
                    break
                elif command == 'stats':
                    self.show_statistics()
                    continue
                elif command == 'skip':
                    print("⏭️ Skipped")
                    self.current_index += 1
                    continue
                elif command == 'undo':
                    self.undo_last_label()
                    continue
                
                # Apply all labels
                for col, label_val in labels.items():
                    self.labeling_df.loc[self.current_index, col] = label_val
                
                self.labeled_count += 1
                self.session_stats[labels['priority']] += 1
                
                print(f"✅ Labeled as: {labels}")
                self.current_index += 1
                
                # Save progress more frequently for large datasets
                if self.labeled_count > 0 and self.labeled_count % 5 == 0:
                    self.save_progress()
                    
                # Show milestone progress
                if self.labeled_count % 50 == 0:
                    progress_pct = (self.labeled_count / len(self.labeling_df)) * 100
                    print(f"🎉 Milestone: {self.labeled_count} notifications labeled ({progress_pct:.1f}% complete)")
            
            # Final save
            self.save_progress()
            self.save_labeled_data()
            
            if self.current_index >= len(self.labeling_df):
                print(f"\n🎉 LABELING COMPLETED! All {len(self.labeling_df)} notifications processed.")
            
        except KeyboardInterrupt:
            print(f"\n\n⏹️ Labeling interrupted by user")
            self.save_progress()
            self.save_labeled_data()
        except Exception as e:
            print(f"\n❌ Error during labeling: {e}")
            self.save_progress()

def main():
    """Main function"""
    print(f"🏷️ NOTIFICATION LABELING TOOL")
    print(f"{'='*40}")
    
    # Check if data file exists
    data_file = "data/cleaned_filtered_notifications.csv"
    if not os.path.exists(data_file):
        print(f"❌ Error: Data file not found at {data_file}")
        print(f"Please run the data cleaning script first:")
        print(f"python scripts/clean_filter_notifications.py")
        return
    
    # Create labeler and start
    labeler = NotificationLabeler()
    labeler.start_labeling()

if __name__ == "__main__":
    main()
