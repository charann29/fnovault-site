# F&O Turnover Calculator — Canonical Calculation Spec

Owner: FnOTax India Editorial Board
Scope: `/tools/fno-turnover-calculator/`
Authority: ICAI Guidance Note on Tax Audit u/s 44AB (Revised 2025), Tenth Edition, Direct Taxes Committee — para 5.11(b).
Effective: AY 2026-27 onwards. For AY 2024-25 and AY 2025-26, the GN 2022 method applies (option-sale premium **not** mandatory in turnover); for AY 2026-27 and later, GN 2025 governs.

This spec is the single source of truth. All calculator code, test cases, and PDF/CSV output must conform. No other source overrides this file.

---

## 1. Inputs

| Field | Symbol | Type | Constraint | Notes |
|---|---|---|---|---|
| Favourable differences | `F` | number (INR) | `>= 0` | Sum of all profit-trade differences (per trade or aggregate). Must be entered as a positive number. |
| Unfavourable differences | `U` | number (INR) | `>= 0` | Sum of all loss-trade differences, expressed as a **positive number** (the absolute value of losses). |
| Option-sale premium | `P` | number (INR) | `>= 0` | Total premium received on sale of options (writing/selling side). Only the premium received counts here. |
| Premium-already-included toggle | `I` | boolean | true/false | If `true`, the broker P&L already includes option-sale premium in the per-trade result (treated as "transaction result"). |

### Input normalisation

- Strip thousands separators (`,`) before parsing.
- Parse via `Number.parseFloat`; if `!Number.isFinite(x)`, treat as `0`.
- Clamp at zero: `max(x, 0)`. Negative inputs are rejected silently (not summed as negatives).
- No upper bound. Indian retail F&O notional can be ₹10cr+; we accept arbitrary precision but round display to whole rupees.

---

## 2. Formula

```
effective_premium = I ? 0 : P
turnover          = F + U + effective_premium
```

### Why the toggle exists

ICAI GN 2025 para 5.11(b) requires option-sale premium to be **included** in turnover. However, many broker P&L reports (Zerodha, Upstox, Dhan, etc.) compute the per-trade result by netting option premiums into the trade outcome. In that case, adding `P` again would double-count premium income. The toggle prevents that double-count by setting `effective_premium = 0` when the user confirms premium is already inside the trade differences.

This is the proviso to para 5.11(b): "Premium received on sale of options is also to be included in turnover. However, where the premium received has already been included in determining net profit on transactions, separate inclusion is not warranted."

---

## 3. Canonical test cases

| # | F | U | P | I | Expected turnover | Reason |
|---|---|---|---|---|---|---|
| 1 | 1000 | 500 | 250 | false | 1750 | Baseline GN 2025 case (verified). |
| 2 | 1000 | 500 | 250 | true | 1500 | Premium already inside trade differences. |
| 3 | 0 | 0 | 0 | false | 0 | Empty state. |
| 4 | 50000 | 30000 | 0 | false | 80000 | Futures-only trader (no options). |
| 5 | 0 | 0 | 75000 | false | 75000 | Pure option-seller, P&L not given (degenerate; user should normally enter F and U separately). |
| 6 | 0 | 0 | 75000 | true | 0 | Pure option-seller, premium already inside trade result — but no trade result entered. Calculator surfaces zero; UI should warn. |
| 7 | 100000 | 50000 | 25000 | false | 175000 | Mixed futures + options writer. |
| 8 | "1,00,000" | "50,000" | "25,000" | false | 175000 | Indian-format thousands separators normalised. |
| 9 | -1000 | 500 | 0 | false | 500 | Negative input clamped to zero. |
| 10 | "abc" | 500 | 0 | false | 500 | Non-numeric input treated as zero. |
| 11 | 1.5 | 2.7 | 3.8 | false | 8 (displayed) / 8.0 (internal) | Fractional inputs; display rounds to whole rupee. |

Test case #1 is the **anchor** — every release must reproduce ₹1,750. Test case #2 is the **proviso anchor** — every release must reproduce ₹1,500.

---

## 4. Output

- **Display**: `Turnover: ₹X,XX,XXX` using `Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 })`.
- **Internal precision**: full float, no rounding until display.
- **CSV export**: includes raw inputs (F, U, P, I), computed effective_premium, turnover, formula expression, GN version (2025), and ICAI para reference.
- **PDF export**: same data as CSV plus the methodology paragraph from §2 and a "Official sources" footer listing ICAI GN 2025 (para 5.11(b)) and the two governing statute URLs.

### PDF source line (canonical)

> Computed per ICAI Guidance Note on Tax Audit u/s 44AB (Revised 2025), Tenth Edition, Direct Taxes Committee, para 5.11(b). Effective AY 2026-27 onwards. For AY 2024-25 and AY 2025-26 use the GN 2022 method.

### Statute URLs (canonical, verified)

- Income-tax Act, 1961 (India Code consolidated PDF): https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf
- Income-tax Act, 2025 — CBDT (official landing): https://www.incometaxindia.gov.in/income-tax-act-20251

---

## 5. Out of scope (deliberately)

- Per-scrip vs trade-by-trade aggregation (handled upstream by broker reports; calculator accepts already-aggregated totals).
- Brokerage/STT/GST netting — turnover is **gross** of expenses (separate article).
- Speculative vs non-speculative classification (F&O is non-speculative under s.43(5)(d); separate guide).
- Currency conversion (INR only).
- 44AB threshold application (handled by `/tools/fno-audit-checker/`).
- ITR-3 schedule mapping (handled by `/tools/itr-3-vs-itr-4-checker/`).

---

## 6. Change control

Any change to formula, inputs, test cases, or canonical sources requires:

1. Update this spec.
2. Update calculator code in `src/pages/tools/fno-turnover-calculator/index.astro`.
3. Update PDF + CSV output strings.
4. Re-run the 11 test cases (manual until automated harness exists).
5. Bump `updated` frontmatter on the calculator page.
6. Note the change in CHANGELOG when one exists.
