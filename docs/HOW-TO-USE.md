# How to use naom-scraper

A step by step guide for beginners. No coding needed. About 10 minutes the first time.

## 1. Install (one time)

**On Windows**

1. Install Python from [python.org/downloads](https://www.python.org/downloads/), version 3.10 or newer. On the first screen, tick **Add Python to PATH**.
2. Open the Start menu, type **PowerShell** and open it.
3. Paste this and press Enter:

```powershell
python -m pip install https://github.com/TechNaom/naom-scraper/archive/refs/heads/main.zip
```

**On Mac or Linux**

Open Terminal and paste these one by one:

```bash
python3 -m venv ~/naom
source ~/naom/bin/activate
pip install https://github.com/TechNaom/naom-scraper/archive/refs/heads/main.zip
```

Each time you open a new Terminal, run the `source` line again first.

**Check that it works**

```
naom-scraper engines
```

You should see a list with `http` marked **ready**.

## 2. Go to the folder where you want your files

```
cd Desktop
```

## 3. Get what you need

Change the address in each example to your own page. Always include `https://`.

| I want | Command |
| --- | --- |
| The page as clean text | `naom-scraper get https://example.com -o page.md` |
| The pictures | `naom-scraper get https://example.com --images pictures -o page.md` |
| Many pages of one site | `naom-scraper crawl https://example.com --max-pages 10 -o site.md` |
| Everything as data for a program | `naom-scraper get https://example.com -f json -o page.json` |

`-o` is the name of the file to save. Without it, the result shows on the screen.

## 4. Make a table for Excel

This needs two things from the page: the block that repeats, and the values inside it.

1. Open the page in Chrome. Right click a product name and choose **Inspect**.
2. A panel opens with the page's code. Look for a word after `class=` on the box around one product, such as `class="item"`. In the command, write it with a dot: `.item`
3. Do the same for the name and the price.

```
naom-scraper get https://books.toscrape.com --each "article.product_pod" --field "name=h3 a@title" --field "price=.price_color" -f csv -o books.csv
```

Double click `books.csv` and it opens in Excel. This practice site is made for learning, so try it first.

- `--each` is the block that repeats.
- `--field "price=.price_color"` means: make a column called price, from this class.
- `@title` takes an attribute, not the visible text.

**Tip:** paste the panel's code into any AI chat and ask, "Give me the CSS selectors for the name and price."

## 5. If the page comes back empty

Some pages are built by JavaScript after they open. For those, add the browser engine once:

```
python -m pip install "naom-scraper[crawl4ai] @ https://github.com/TechNaom/naom-scraper/archive/refs/heads/main.zip"
crawl4ai-setup
```

Then add `-e crawl4ai` to your command:

```
naom-scraper get https://example.com -e crawl4ai -o page.md
```

## 6. Messages you may see

| Message | What it means | What to do |
| --- | --- | --- |
| `naom-scraper is not recognized` | Windows cannot find it | Use `python -m naom_scraper.cli` in its place, or install Python again with **Add Python to PATH** ticked |
| `Not a web address` | `https://` is missing | Add it at the start |
| `robots.txt does not allow` | The site asks tools not to read this page | Choose another page. Use `--no-robots` only for your own site or with permission |
| `answered 403` or `429` | The site refused, or you asked too often | Stop. Try later with a longer gap, such as `--delay 5` |
| `CSV needs --field, and nothing matched` | The class names are wrong, or the page uses JavaScript | Check step 4, then step 5 |

## 7. Use it from Claude Code

Type these inside Claude Code, one time:

```text
/plugin marketplace add TechNaom/naom-scraper
/plugin install naom-scraper@naom-scraper
```

Restart Claude Code. Then just ask: *"Make an Excel table of the names and prices on this page: https://books.toscrape.com"*

Do step 1 first, because the plugin uses the same command.

## 8. Update to the newest version

```
python -m pip install --upgrade --force-reinstall --no-deps https://github.com/TechNaom/naom-scraper/archive/refs/heads/main.zip
```

## Please remember

Check a site's terms before you collect from it. Be careful with people's personal details, and do not publish other people's pictures or text as your own.

Stuck? [Open an issue](https://github.com/TechNaom/naom-scraper/issues) with your command and the message you saw.
