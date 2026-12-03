# The decimal places of a cost — research of November 2026

Point-in-time research into the public facts behind one choice: how many decimal places a report table gives a cost
in a currency named by an ISO 4217 code (USD, EUR, JPY, …), and where a per-currency number of decimal places could
come from. Facts are the state of the sources on 2026-11-30, the day they were read, and change with new amendments of
ISO 4217, new CLDR releases, and provider pages; this file is not updated. Primary sources only: the ISO 4217
Maintenance Agency (SIX), the Unicode CLDR repository and its specification (UTS #35), the Python documentation, and
the public pages of Anthropic, Z.ai, and Apple. The counts come from a standard-library script run with `python -I`
on files downloaded into a temporary folder; the script was kept in a different temporary folder and is not part of
the repository. Nothing here is measured on the owner's data.

## Sources

Read 2026-11-30:

- ISO 4217 [List One, XML][list-one].
- SIX data standards page (ISO 4217 section):
  https://www.six-group.com/en/products-services/financial-information/data-standards.html
- SIX [overview of past amendments][overview], XLSX.
- SIX amendments [175][a175], [176][a176], [177][a177], [178][a178], [179][a179], and [180][a180], PDF; the same
  address with the number 181 returns HTTP 404.
- CLDR downloads page: https://cldr.unicode.org/index/downloads; GitHub releases and tags of
  `github.com/unicode-org/cldr` (API `releases` and `git/matching-refs/tags/release-49`).
- `common/supplemental/supplementalData.xml` at the tags `release-49`, `release-48`, and `release-47`, from
  `https://raw.githubusercontent.com/unicode-org/cldr/<tag>/common/supplemental/supplementalData.xml`.
- UTS #35 Part 3, Numbers (CLDR version 49, 2026-10-21): https://unicode.org/reports/tr35/tr35-numbers.html
- Python 3.15.2 documentation: https://docs.python.org/3/library/locale.html,
  https://docs.python.org/3/library/decimal.html, https://docs.python.org/3/py-modindex.html
- Claude Help Center: https://support.claude.com/en/articles/8325606-what-is-the-pro-plan,
  https://support.claude.com/en/articles/16607638-understanding-your-pro-max-or-ultra-plan-invoices,
  https://support.claude.com/en/articles/9267289-how-is-my-team-plan-bill-calculated,
  https://support.claude.com/en/articles/11526368-how-am-i-billed-for-my-enterprise-plan,
  https://support.claude.com/en/articles/14051822-notice-regarding-consumption-tax-jct-for-japanese-customers, and the
  help-center search `https://support.claude.com/en/?q=currency`.
- Z.ai: https://docs.z.ai/guides/overview/pricing, https://docs.z.ai/legal-agreement/subscription-terms.md,
  https://docs.z.ai/devpack/faq.md, https://docs.z.ai/llms.txt
- Apple: https://developer.apple.com/documentation/advancedcommerceapi/prices.md,
  https://developer.apple.com/help/app-store-connect/reference/financial-report-regions-and-currencies/
- In the repository: [windows-zones-2026-11.md](windows-zones-2026-11.md),
  [configuration.md](../spec/configuration.md) (the time-zone paragraphs), and
  [model-cost-2026-11.md](model-cost-2026-11.md) (read 2026-11-26, for the currencies of the Anthropic API).

[list-one]: https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/lists/list-one.xml
[overview]: https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/lists/overview-amendments.xlsx
[a175]: https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl-currency-iso-amendment-175.pdf
[a176]: https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl-currency-iso-amendment-176.pdf
[a177]: https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl-currency-iso-amendment-177.pdf
[a178]: https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl-currency-iso-amendment-178.pdf
[a179]: https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl-currency-iso-amendment-179.pdf
[a180]: https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/amendments/dl-currency-iso-amendment-180.pdf

## Summary

1. ISO 4217 List One is published 2026-09-17 and holds 178 distinct alphabetic codes: 139 with minor unit 2, 17 with
   0, 7 with 3, 2 with 4, and 13 with "N.A." (precious metals, bond-market units, SDR, Sucre, ADB unit, test and
   no-currency codes).
2. SIX issued 2 amendments in 2023, 1 in 2024, 3 in 2025, and none in 2026 up to 2026-11-30; none of them changed the
   minor unit of an existing code. They added XCG, ZWG, and XAD (each with minor unit 2) and moved ANG, ZWL, CUC, and
   BGN to the historical list; Bulgaria joined EUR on 2026-01-01.
3. CLDR 49 (tag `release-49`, 2026-10-22) is the latest CLDR release. Its `fractions` element has a `DEFAULT` row of
   2 digits and 76 rows in total. For 15 current ISO codes its `digits` is lower than the ISO minor unit (14 codes
   from 2 to 0, IQD from 3 to 0), and the 13 "N.A." codes get 2. CLDR changed `digits` of COP, HUF, IDR, PKR, and RSD
   between releases 47 and 49, PKR twice.
4. CLDR adds `cashDigits` and `cashRounding` for cash transactions, "as opposed to a quantity that would appear in a
   more formal setting, such as on a bank statement"; 18 current ISO codes carry one of them.
5. The Python standard library holds no per-currency decimal data: `localeconv()` gives `frac_digits` and
   `int_frac_digits` of the locale of the process (127, `CHAR_MAX`, in the C locale where a program starts), and no
   module of the module index names a currency. `Decimal.quantize` with `ROUND_HALF_UP` rounds "to nearest with ties
   going away from zero"; the default context rounds with `ROUND_HALF_EVEN`.
6. Anthropic prices the Pro subscription at "$20 per month (US), with pricing in your local currency where
   supported", bills self-serve Enterprise "in USD only", and publishes no list of the local currencies; Z.ai states
   "All prices are in USD" and does not state a charge currency. Apple's App Store supports "either zero or two
   decimal places for prices, depending on the currency": 21 currencies with 0, of which 17 have minor unit 2 in ISO
   4217, and 23 with 2; none with 3.
7. The program already ships a table cut from one CLDR release as data (the Windows time-zone names of `release-49`)
   and refreshes it by a recorded re-cut procedure gated by a test.

## 1. ISO 4217 from SIX

**The maintenance agency.** The SIX data standards page states: "SIX is the official Maintenance Agency of these
currency codes under ISO 4217", and "Changes to the currency codes lists occur if a currency is created, withdrawn or
parts thereof altered." It offers List One ("Current Currencies & Funds") as XLS and XML, List Two (fund codes) and
List Three (historical currencies and funds), and the latest amendment, number 180.

**List One.** The root element of the XML reads `<ISO_4217 Pblshd="2026-09-17">`. Counted in the downloaded file:

- 280 `CcyNtry` rows, of which 3 have no code (Antarctica; Palestine, State of; South Georgia and the South Sandwich
  Islands: "No universal currency"); 178 distinct alphabetic codes; no code has two different minor units.
- Minor unit 2: 139 codes.
- Minor unit 0: 17 codes — BIF CLP DJF GNF ISK JPY KMF KRW PYG RWF UGX UYI VND VUV XAF XOF XPF.
- Minor unit 3: 7 codes — BHD IQD JOD KWD LYD OMR TND.
- Minor unit 4: 2 codes — CLF UYW.
- Minor unit "N.A.": 13 codes — XAG XAU XBA XBB XBC XBD XDR XPD XPT XSU XTS XUA XXX.

USD, EUR, and CNY have minor unit 2, JPY 0, KWD 3; BGN is no longer in List One.

**Amendments 2023 to 2026.** The overview XLSX lists amendments by number and date (the latest row is 179); amendment
180 is on the data standards page. Each PDF was read:

- **175**, issued 2023-03-31: a public notice of the Bank of Sierra Leone on the redenomination of "the Sierra
  Leonean LEONE (SLE/925)" (a further extension of the transition period); no list change.
- **176**, issued 2023-12-06, "Effective from 31st March 2025": Curaçao and Sint Maarten, Caribbean Guilder, XCG, 532,
  minor unit 2, added to List One; Netherlands Antillean Guilder, ANG, 532, minor unit 2, moved to List Three.
- **177**, issued 2024-06-20, "Effective from 25 June 2024": Zimbabwe Gold, ZWG, 924, minor unit 2, added to List
  One; "Effective from 1 September 2024": Zimbabwe Dollar, ZWL, 932, minor unit 2, moved to List Three.
- **178**, issued 2025-02-04, "Effective as per immediate effect": Cuba, Peso Convertible, CUC, 931, to List Three,
  withdrawal date 2021-06.
- **179**, issued 2025-05-02, "Effective from 12 May 2025": Arab Monetary Fund, Arab Accounting Dinar, XAD, 396, minor
  unit 2, added to List One and List Two — "The decimal for the currency is set to 1.00, which corresponds to a Minor
  Unit of 2."
- **180**, issued 2025-09-22, "Effective from 1st of January 2026": Bulgaria, Euro, EUR, 978, minor unit 2, in List
  One; "Effective from 01.01.2026": Bulgarian Lev, BGN, 975, minor unit 2, to List Three.

Counts: 2 amendments in 2023, 1 in 2024, 3 in 2025, 0 in 2026 (the data standards page names 180 as the latest, and
the address of amendment 181 returns HTTP 404). No amendment of these years changed the minor unit of a code that
stays in List One; every added code has minor unit 2.

## 2. CLDR currency fractions

**Release.** The CLDR downloads page lists `| 49 | 2026-10-22 | [v49](/downloads/cldr-49) |` as the newest release,
with 48.2 (2026-03-17) and 48.1 (2026-01-08) before it, and nothing later. The newest GitHub release of
`unicode-org/cldr` is `release-49` ("CLDR 49", published 2026-10-21T22:13:30Z); the tags that begin with `release-49`
are the release and its alpha, beta, and milestone tags; no tag begins with `release-5`.

**The `fractions` element of `release-49`.** `common/supplemental/supplementalData.xml` opens `<currencyData>` with
`<fractions>` and 76 `info` rows. Its default row, verbatim:

```xml
<info iso4217="DEFAULT" digits="2" rounding="0"/>
```

The specification defines the attributes (UTS #35 Part 3, section "Currency Fraction Digits and Rounding
(`fractions`)"):

- `iso4217`: "If a particular currency does not occur in the fractions list, then it is given the defaults listed for
  the next two attributes."
- `digits`: "the minimum and maximum number of decimal digits normally formatted." "The default is 2." "This value of
  this field is based on the "minor unit" value from ISO 4217, but may deviate from ISO 4217 where there is compelling
  evidence for different customary practice."
- `rounding`: "the rounding increment, in units of 10-digits. The default is 0, which means no rounding is to be done."
  (The exponent is a superscript in the page: 10 to the power minus `digits`.)
- `cashDigits`: "the number of decimal digits to be used when formatting quantities used in cash transactions (as
  opposed to a quantity that would appear in a more formal setting, such as on a bank statement). If absent, the
  value of "digits" should be used as a default."
- `cashRounding`: "the cash rounding increment, in units of 10-cashDigits. […] This is the rounding increment to be
  used when formatting quantities used in cash transactions (as opposed to a quantity that would appear in a more
  formal setting, such as on a bank statement). If absent, the value of "rounding" should be used as a default."

The same part states: "The number of decimal places **and** the rounding for each currency is not locale-specific
data". The file carries no comment on the `fractions` element.

**Where CLDR 49 `digits` differs from the ISO 4217 minor unit.** Compared for the 178 codes of List One (a code with
no row takes the `DEFAULT` of 2):

| Code | ISO 4217 minor unit | CLDR 49 `digits` |
| :--- | :--- | :--- |
| AFN | 2 | 0 |
| ALL | 2 | 0 |
| COP | 2 | 0 |
| HUF | 2 | 0 (and `cashRounding="5"`) |
| IDR | 2 | 0 |
| IQD | 3 | 0 |
| IRR | 2 | 0 |
| KPW | 2 | 0 |
| LAK | 2 | 0 |
| LBP | 2 | 0 |
| MGA | 2 | 0 |
| MMK | 2 | 0 |
| SOS | 2 | 0 |
| SYP | 2 | 0 |
| YER | 2 | 0 |
| XAU | N.A. | 2 (own row) |
| XAG XBA XBB XBC XBD XDR XPD XPT XSU XTS XUA XXX | N.A. | 2 (`DEFAULT`) |

No code has more CLDR digits than ISO minor units. The other ISO codes with minor unit 0, 3, or 4 have the same value
in CLDR (for example JPY 0, KWD 3, CLF 4, UYW 4). RSD is not a difference: ISO 2, CLDR `digits="2"` with
`cashDigits="0"`. The 76 rows include `DEFAULT` and 14 codes that are not in List One (ADP BYR ESP ITL LUF MGF MRO SLL
STD TMM TRL VEF ZMK ZWD).

**Cash attributes.** 18 codes of List One carry `cashDigits` or `cashRounding` in CLDR 49: AMD, CRC, CZK, GYD, MNT,
MUR, NOK, PKR, RSD, SEK, TWD, TZS, UZS (`digits` 2, `cashDigits` 0), CAD and CHF (`cashRounding` 5), DKK
(`cashRounding` 50), HUF (`digits` 0, `cashRounding` 5), MRU (`cashDigits` 2, `cashRounding` 20).

**Change between releases.** Diffing the `fractions` rows of the three tags:

- `release-47` → `release-48` (73 → 75 rows): COP, HUF, IDR, and PKR changed from `digits="2"` with `cashDigits="0"`
  to `digits="0"` (HUF with `cashRounding="5"`); rows for XAD and XAU (`digits="2"`) added.
- `release-48` → `release-49` (75 → 76 rows): PKR and RSD changed from `digits="0"` to `digits="2"` with
  `cashDigits="0"`; a row for MRU (`digits="2"`, `cashDigits="2"`, `cashRounding="20"`) added.

## 3. The Python standard library

**`locale`.** `locale.localeconv()` "Returns the database of the local conventions as a dictionary." Under
`LC_MONETARY` it lists `'frac_digits'`, "Number of fractional digits used in local formatting of monetary values", and
`'int_frac_digits'`, "Number of fractional digits used in international formatting of monetary values"
([locale](https://docs.python.org/3/library/locale.html)). The function takes no currency code; the values belong to
the locale of the process: "The C standard defines the locale as a program-wide property", "Initially, when a program
is started, the locale is the C locale, no matter what the user’s preferred locale is", and "setlocale() is not
thread-safe on most systems." `locale.currency(val, …)` "Formats a number val according to the current LC_MONETARY
settings." Observed with Python 3.12 under the starting C locale: `frac_digits` and `int_frac_digits` are 127, the
value of `locale.CHAR_MAX`, and `int_curr_symbol` is empty.

**No currency data.** The Python module index ([py-modindex](https://docs.python.org/3/py-modindex.html)) contains the
string "currenc" 0 times: no standard module is named or described for currencies. The `decimal` documentation shows
a recipe, `moneyfmt(value, places=2, curr='', …)`, whose `places` the caller gives ("required number of places after
the decimal point").

**`decimal`.** `quantize(exp, rounding=None, context=None)`: "Return a value equal to the first operand after rounding
and having the exponent of the second operand." "If the exponent of the second operand is larger than that of the
first then rounding may be necessary. In this case, the rounding mode is determined by the rounding argument if given,
else by the given context argument; if neither argument is given the rounding mode of the current thread’s context is
used." `decimal.ROUND_HALF_UP`: "Round to nearest with ties going away from zero." `decimal.ROUND_HALF_EVEN`: "Round
to nearest with ties going to nearest even integer." The default context reads `Context(prec=28,
rounding=ROUND_HALF_EVEN, …)` ([decimal](https://docs.python.org/3/library/decimal.html)). Observed with Python 3.12:
`Decimal('0.125').quantize(Decimal('0.01'))` gives `0.12` in the default context and `0.13` with
`rounding=ROUND_HALF_UP`; `Decimal('0.0004')` quantized to `0.01` with `ROUND_HALF_UP` gives `0.00`.

## 4. The currencies in which providers bill

**Anthropic, subscriptions.** "The Pro plan is available for $20 per month (US), with pricing in your local currency
where supported." "Monthly pricing varies by region, and some regions include applicable taxes in the displayed price
while others add tax at checkout." "Visit claude.ai/upgrade or check your mobile app store for current pricing in your
region." (What is the Pro plan?, updated October 30, 2026.) The invoice article (updated "over 3 weeks ago", no date
shown) states: "Some subscribers pay their subscriptions using a different currency than the currency (or currencies)
new subscribers would be offered in their region." The Team article (updated October 30, 2026): "Prices shown are for
US customers and exclude applicable taxes." "Pricing, currency, and tax handling vary by region." The Enterprise
article (updated October 13, 2026): "Self-serve Enterprise plans are billed in USD only." The Japanese consumption-tax
notice (updated March 16, 2026): "No. Your billing currency remains unchanged." "The JCT amount will be shown in
Japanese Yen (JPY) on your Tax Qualified Invoice." Which local currencies are supported: not stated — the help-center
search for "currency" returns ten articles, none with a list of currencies.

**Anthropic, API.** The pricing page states "All prices are in USD" and "All payments are in USD", and the analytics
API field `currency` is "Currently always `"USD"`" ([model-cost-2026-11.md](model-cost-2026-11.md), sections 2 and 5,
read 2026-11-26; not read again for this note).

**Z.ai.** The pricing page: "All prices are in USD." (prices per million tokens, the smallest $0.004, with up to three
decimal places). The subscription terms: "You authorize us to charge your Payment Method for the applicable fees and
any taxes." — the currency of the charge is not stated. The coding-plan FAQ gives an example in USD ("If a plan costs
100 USD, …") and says nothing of a local currency: not stated. The domestic platform prices in CNY
([model-cost-2026-11.md](model-cost-2026-11.md), section 3); CNY has minor unit 2.

**Apple App Store.** "The App Store supports either zero or two decimal places for prices, depending on the currency."
"Don’t exceed the supported number of decimal places when you supply a price in the Advanced Commerce API." It
recommends "the 900 price points that the App Store supports across 175 storefronts and 44 currencies" and lists them
in two tables (Specifying prices for Advanced Commerce SKUs):

- 0 decimal places, 21 currencies: CLP COP DKK HKD HUF IDR INR JPY KRW KZT MXN NGN NOK PHP PKR RUB SEK THB TWD TZS VND.
- 2 decimal places, 23 currencies: AED AUD BGN BRL CAD CHF CNY CZK EGP EUR GBP ILS MYR NZD PEN PLN QAR RON SAR SGD
  TRY USD ZAR.

Against ISO 4217 List One: 17 of the 21 zero-decimal currencies have minor unit 2 in ISO (COP DKK HKD HUF IDR INR KZT
MXN NGN NOK PHP PKR RUB SEK THB TWD TZS); of these, CLDR 49 gives `digits` 0 to COP, HUF, and IDR, and `cashDigits` 0
to NOK, PKR, SEK, TWD, and TZS. BGN is in Apple's two-decimal table though ISO moved it to List Three on 2026-01-01.
No currency with 3 decimal places appears in either Apple page. The regions page lists 43 report currencies, which
states no minor unit. Whether a Claude subscription bought in an app store is charged by the store's currency rules
is not verified: no page read states it.

**Finding.** No page read states that Anthropic or Z.ai bills in a currency whose minor unit is 3; whether Anthropic's
local currencies include one with minor unit 0 (JPY appears only as the currency of the tax amount on Japanese
invoices) is not verified, because Anthropic publishes no list.

## 5. Precedent in the repository

The program converts Windows time-zone names with a table cut from the territory `001` rows of the `windowsZones` file
of CLDR release 49 (tag `release-49`, 2026-10-22) and held in the program as data, with the release tag named next to
the rows ([configuration.md](../spec/configuration.md); [windows-zones-2026-11.md](windows-zones-2026-11.md)). A
refresh re-cuts the rows of a later CLDR data release by the procedure the windows-zones note records (fetch the file
of the new tag, re-cut, commit as one reviewable diff), and a test that opens every value of the table with `zoneinfo`
gates it.

## Analysis

The question has two parts: the precision of a cost in the JSON document, and the decimal places of a cost in a table.
The runs below use invented data under Python 3.12 with `python -I`.

### The JSON document

- An allocated cost is fee × list-price cost of a part ÷ list-price cost of all the usage of the billing period; the
  division can have no end. The specification promises that the parts add up and that the reports of the weeks of a
  month add up to the report of the month for every project ([metrics.md](../spec/metrics.md) › Cost). Both hold in
  JSON only when every figure is a sum of shares rounded once, on the smallest unit that every figure adds: one agent
  output, and one day part of declared usage.
- The unit of those shares must be far below the precision of a table. A fee of 100.00 over 3,000 equal agent outputs,
  of which a project holds the first 1,000, divided by the largest-remainder method with ties to the earlier output:
  at a unit of 0.01 the three projects get 40.00, 30.00 and 30.00; at a unit of 0.000001 they get 33.334000, 33.333000
  and 33.333000. With 40,000 agent outputs of varied list-price cost spread at random over three projects, the largest
  error of a project at 0.000001 is 0.00002. The error of a group is below its count of agent outputs × 0.000001.
- Python writes a small `Decimal` with an exponent (`1E-7`), which the decimal text of
  [event-schema.md](../spec/event-schema.md) › Encoding refuses; `format(value, "f")` writes `0.0000001`. A list-price
  cost is a product of finite decimals and stays exact.

### The table

- No single fact gives "the decimal places of a currency". ISO 4217 and CLDR 49 disagree on 15 current codes, always
  with fewer places in CLDR (section 2); Apple shows 0 places for 17 codes to which ISO gives 2 (section 4). CLDR
  changed the places of five codes between releases 47 and 49, one of them twice. ISO 4217 changed no minor unit in the
  six amendments of 2023 to 2026.
- The providers whose prices the program ships price in USD (section 4; model-cost-2026-11.md); a subscription can be
  charged in a local currency, and no provider page lists which.
- A frozen report keeps the JSON document and compares its figures, never the text of a table
  ([command-line.md](../spec/command-line.md) › Frozen reports). A rule for the decimal places of a table can therefore
  come in a later version without a difference in any frozen comparison.
- Options for the table: (T1) two decimal places, rounded half up, for every currency; (T2) T1 with a table cut from
  ISO 4217 List One, two places for a code with no minor unit or not in the table; (T3) the same with the `digits` of
  CLDR, as the program already does for the Windows time-zone names; (T4) T2 as a baseline, with an entry of the person
  that gives the places of one currency and wins, as the price table and the provider table already layer.
- T1 and T2 show the same text for the 139 codes of minor unit 2 (USD, EUR, CNY among them) and for the 13 codes with
  none. They differ for the 26 codes of minor unit 0, 3 or 4: T1 shows `3333.33` yen, two places the yen does not use,
  and `33.33` dinar, one place fewer than the dinar uses. T2 shows `3333` yen, but two places for IDR and HUF, which
  CLDR and Apple show with 0. T3 follows display practice more closely, and imports its changes between releases. T4
  lets the person settle each disagreement, at the cost of a new entry, a glossary term, and a `config add` command
  for it.

### Recommendation

- **Best: JSON in millionths of each agent output, and T1 in a table.** It keeps both promises of the specification
  with an error far below one cent, needs no data in the program, and shows every currency the providers price in
  exactly. The places of a currency are a disputed and moving fact, and a rule for them can come later without breaking
  a frozen report.
- **Cleanest: the same.** One sentence for the JSON document, one for the table, no data to refresh.
- **Most general: JSON in millionths of each agent output, and T4 in a table.** Each person can show each currency as
  they read it; its default for every code of minor unit 2 equals T1.
