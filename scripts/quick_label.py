#!/usr/bin/env python3
"""
Quick Labeling Helper
====================

A simplified interface for quick labeling sessions using the new multi-label schema.
This script is ideal for testing labeling criteria on a small, random sample.
"""

import pandas as pd
import os

# --- New: Define the label schemas ---
PRIORITY_MAP = {'p': 'pass', 'n': 'neutral', 'r': 'reject'}
CATEGORY_MAP = {
    '1': 'social', '2': 'transactional', '3': 'promotional', 
    '4': 'communication', '5': 'system', '6': 'news', 
    '7': 'reminder', '8': 'other'
}
URGENCY_MAP = {'h': 'high', 'm': 'medium', 'l': 'low'}
ACTIONABILITY_MAP = {'a': 'actionable', 'i': 'informational'}
# --- End New ---

def get_input_for_label(prompt, options):
    """Helper function to get validated user input for a label."""
    print(f"\n{prompt}")
    for key, desc in options.items():
        print(f"   [{key}] {desc.capitalize()}")
    
    while True:
        user_input = input("👉 Enter choice: ").strip().lower()
        if user_input in options:
            return options[user_input]
        if user_input == 'q':
            return 'quit'
        print("❌ Invalid input. Please choose from the options above.")

def quick_label_sample(n_samples=50):
    """Quick labeling for a small sample with the multi-label schema."""
    
    # Load data
    input_path = "data/cleaned_filtered_notifications.csv"
    if not os.path.exists(input_path):
        print(f"❌ Error: Data file not found at {input_path}")
        return
        
    df = pd.read_csv(input_path).fillna('')
    
    # Get a random sample
    sample_df = df.sample(n=min(n_samples, len(df)), random_state=42)
    
    labeled_records = []
    
    print(f"🚀 Quick labeling {len(sample_df)} notifications with the new multi-label schema.")
    print("Enter 'q' at any prompt to quit and save.")
    print("-" * 50)
    
    try:
        for i, (idx, row) in enumerate(sample_df.iterrows()):
            print(f"\n--- Notification {i + 1}/{len(sample_df)} ---")
            title = row['title'] if str(row['title']) != 'nan' else '(No Title)'
            text = row['text'] if str(row['text']) != 'nan' else '(No Text)'
            print(f"App: {row['app_label']}")
            print(f"Title: {title}")
            print(f"Text: {text}")
            
            # --- New: Multi-step labeling ---
            priority = get_input_for_label("Step 1: Priority", PRIORITY_MAP)
            if priority == 'quit': break
            
            category = get_input_for_label("Step 2: Category", CATEGORY_MAP)
            if category == 'quit': break
            
            urgency = get_input_for_label("Step 3: Urgency", URGENCY_MAP)
            if urgency == 'quit': break
            
            actionability = get_input_for_label("Step 4: Actionability", ACTIONABILITY_MAP)
            if actionability == 'quit': break
            
            # Store the fully labeled record
            record = row.to_dict()
            record['priority'] = priority
            record['category'] = category
            record['urgency'] = urgency
            record['actionability'] = actionability
            labeled_records.append(record)
            print(f"✅ Labeled")
            # --- End New ---

    except KeyboardInterrupt:
        print("\n\n⏹️ Labeling interrupted by user.")

    # Save results
    if labeled_records:
        results_df = pd.DataFrame(labeled_records)
        output_path = "data/quick_labeled_sample.csv"
        results_df.to_csv(output_path, index=False)
        print(f"\n💾 Saved {len(results_df)} labeled notifications to {output_path}")
    else:
        print("\nNo notifications were labeled in this session.")

if __name__ == "__main__":
    quick_label_sample()
