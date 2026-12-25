# PDF tables to Excel

Turns the tables in a PDF into an Excel workbook, then compares every total with the PDF.

![An order report as a PDF on the left, and the same rows in Excel on the right](docs/before-after.png)

## What it does

- Writes one sheet per table, with real numbers and dates, so you can sort and add them up
- Joins a table that continues on the next page
- Adds up the rows and compares the result with the total printed in the PDF. The **Checks** sheet shows each one
- Keeps codes such as `00123` as text, so they don't lose their zeros
- Keeps dates such as `03/04/2026` as text, because they could mean March or April

## Try it

You need Python 3.11 or later.

```sh
pip install -r requirements.txt
python -m pdf_tables samples/sample.pdf
```

```
Table 1: 45 rows from page 1, 2
Table 2: 2 rows from page 3
Table 1, Amount: 54,023.00 (match)
Table 2, Refund: -187.75 (match)
Saved samples/sample.xlsx
```

The exit code is 0 when every total matches, 1 when one is different, and 2 when no file was written. A script can use it to stop on a bad file.

## Limits

- The PDF needs text you can select. For scans, run OCR first. The tool tells you which pages have no text.
- It finds tables that have ruled lines. Tables laid out with spaces only need different settings for each layout.

## Tests

```sh
pip install -r requirements-dev.txt
pytest
```

The sample report is made up. `samples/make_sample.py` creates it.
