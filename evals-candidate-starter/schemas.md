# Output Schemas

This document defines the expected output formats for each file type. The data cleaning agent should transform messy client inputs into these standardized formats.

## Trial Balance

A cleaned trial balance should have exactly these columns:

| Column                | Type   | Description                                          |
| --------------------- | ------ | ---------------------------------------------------- |
| `account_number`      | string | Unique account identifier (e.g., "1000", "1000-100") |
| `account_description` | string | Human-readable account name                          |
| `ending_balance`      | float  | Final balance amount                                 |

### Example

```
account_number | account_description    | ending_balance
---------------|------------------------|---------------
1000           | Cash                   | 50000.00
1100           | Accounts Receivable    | 25000.00
2000           | Accounts Payable       | -35000.00
3000           | Owner's Equity         | -40000.00
                                   SUM =  0.00
```

---

## Fixed Assets

A cleaned fixed asset schedule should have exactly these columns:

| Column            | Type   | Description                                                                     |
| ----------------- | ------ | ------------------------------------------------------------------------------- |
| `asset`           | string | Asset name or description                                                       |
| `class`           | string | Asset classification (e.g., "Equipment", "Furniture", "Leasehold Improvements") |
| `date_in_service` | date   | Date the asset was placed in service (YYYY-MM-DD)                               |
| `cost`            | float  | Original acquisition cost                                                       |

### Example

```
asset              | class                  | date_in_service | cost
-------------------|------------------------|-----------------|--------
Office Furniture   | Furniture              | 2023-01-15      | 2500.00
Server Equipment   | Computer Equipment     | 2023-03-01      | 15000.00
HVAC System        | Leasehold Improvements | 2022-06-15      | 45000.00
```
