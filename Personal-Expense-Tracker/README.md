
# PennyBloom — Expense Tracker

A personal desktop Personal Expense Tracker built with Python and CustomTkinter.

## Features

- Add new expenses
- Edit existing expenses
- Delete expenses
- Track total spending
- View highest expense
- Search expenses
- Filter by category
- Sort expenses by amount
- View category-wise spending
- Save expenses using JSON
- Validate expense titles, amounts, dates, and categories
- Handle invalid or corrupted JSON data
- Handle file-saving errors safely
- Prevent invalid expenses from being saved

## Technologies

- Python
- CustomTkinter
- Tkinter
- JSON

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
```

Move into the project folder:

```bash
cd PennyBloom-Expense-Tracker
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the application

```bash
python evergreen_expense_tracker.py
```

> Make sure the filename in this command matches your actual Python file.

## Data Storage

Expenses are automatically stored in `expenses.json` beside the Python application.

The application validates expense data and handles file errors to help protect saved records.

## Error Handling

PennyBloom includes validation to prevent:

- Empty expense titles
- Invalid or non-numeric amounts
- Zero or negative amounts
- Invalid dates
- Invalid expense categories
- Invalid or corrupted expense records

It also handles saving errors and protects existing data when an update cannot be saved.

## Color Palette

- Beige: `#F5EBDD`
- Coral: `#F95D3E`
- Blue: `#315B8C`
- Dark Brown: `#413333`
