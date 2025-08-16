# Notification Labeling Guide

## Quick Start

### Option 1: Full Interactive Labeling (Recommended)
```bash
cd /home/itsharsh/Documents/noto_classifier
python scripts/label_notifications.py
```

**Features:**
- Smart sampling across all apps (20 samples per app)
- Progress saving and resume capability
- Undo functionality
- Real-time statistics
- Creates `data/labeled_notifications.csv`

### Option 2: Quick Sample Labeling (For Testing)
```bash
python scripts/quick_label.py
```

**Features:**
- Labels 50 random notifications quickly
- Good for testing your labeling criteria
- Creates `data/quick_labeled_sample.csv`

## Labeling Guidelines

### **Pass (Important/High Priority)**
✅ **Show these to the user immediately**

Examples:
- `"Meeting in 5 minutes! 🚨"` (Calendar)
- `"Your card was charged $50.00"` (Banking)
- `"Security alert: New login detected"` (Security)
- `"Breaking: Major news event"` (News)
- `"Message from Mom: Call me"` (Messages)

### **Neutral (Medium Priority)**  
⚠️ **Let user decide whether to see**

Examples:
- `"John liked your photo"` (Social media)
- `"New episode of your show is available"` (Entertainment)
- `"Weekly summary: 5 new emails"` (Email)
- `"App update available"` (System)
- `"Reminder: Grocery shopping"` (Reminders)

### **Reject (Low Priority/Spam)**
❌ **Don't show to user**

Examples:
- `"Daily login bonus! 🎁 Claim now"` (Gaming)
- `"50% off sale! Limited time!"` (Shopping)
- `"Battery at 80%"` (System - not actionable)
- `"You have 99+ unread emails"` (Information overload)
- `"Rate our app 5 stars!"` (App promotion)

## Tips for Efficient Labeling

1. **Start with 500-1000 labels** to test your model
2. **Be consistent** - establish your criteria early
3. **Consider context** - same text from different apps might have different priorities
4. **Think about user intent** - would YOU want to see this notification?
5. **Handle emojis** - they often indicate sentiment (🚨 = urgent, 🎁 = promotional)

## Progress Tracking

The script automatically saves:
- `data/labeling_progress.json` - Your current position
- `data/labeled_notifications.csv` - Your labeled data
- Statistics about your labeling session

## After Labeling

Once you have 1000+ labeled samples:
1. Review the label distribution (`stats` command)
2. Check for class imbalance
3. Start training your MobileBERT model
4. Use active learning to label more efficiently

## Keyboard Shortcuts

- `p` or `1` → Pass
- `n` or `2` → Neutral  
- `r` or `3` → Reject
- `s` → Skip
- `u` → Undo
- `q` → Quit and save
- `stats` → Show statistics
