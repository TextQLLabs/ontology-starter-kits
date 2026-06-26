# MCC — Merchant Category Codes (ISO 18245)

**What:** a 4-digit code on every card transaction identifying the merchant's line of business
(e.g. 5812 = restaurants, 5411 = grocery stores, 5541 = fuel). The primary transaction-classification
system — the FinServ analog of a diagnosis code: useless raw, powerful once grouped into categories.

**Source (free):** the code list is published by the card networks (Visa/Mastercard merchant-data
manuals) and mirrored in IRS **Publication 1220** (1099-K reporting appendix). There is no single
authoritative open CSV, so we ship a representative seed and you load the network's full list.

## Table: `terminology.mcc_codes` / `mcc_codes.csv`
| column | notes |
|---|---|
| `mcc` | 4-digit code (zero-padded) |
| `description` | merchant line of business |
| `category` | our analytic grouping (Dining, Travel, Groceries, Fuel, Retail, Health, Bills, …) |

The `category` column is our rollup (not part of the ISO standard) — it's what analysts actually
filter on. Adjust the category mapping to the customer's reporting taxonomy if they have one.

## Join
`dimensions/merchant.tql`: `LPAD(CAST(t.mcc AS VARCHAR),4,'0') = mcc_codes.mcc`. Seed-free spend sets
(inline MCC ranges) are in `filters/transaction.tql` for demo use without the crosswalk.

## Sample
```
mcc,description,category
5812,Eating Places and Restaurants,Dining
5411,Grocery Stores and Supermarkets,Groceries
5541,Service Stations Fuel,Fuel
4511,Airlines and Air Carriers,Travel
```
