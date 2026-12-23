# Quran Mejwad · مصحف التجويد

Arabic-first, single-page Hafs reader built with Next.js. It supports selectable verses, Tajweed colors, two presentations, recitation, Al-Muyassar tafsir, English translations, zoom and a compact reading bar.

## Local setup

The repository contains application code and validation reports. The private PDF, page artwork, fonts, downloaded datasets and generated reader are excluded. A clean checkout can run the code checks without these assets. Reading requires the local setup below.

Use Windows PowerShell with Node.js 22.14 or later, Python 3.12, and curl.exe. Place an authorized copy of the matching 685-page Dar Al-Maarifah scan in `source/mushaf.pdf`. Set `MADINAH_APP` to the local Mushaf Publisher installation containing the four PNG files in `Images/Hafs`. See [content inventory](docs/CONTENT_LICENSES.md).

~~~powershell
npm.cmd ci
python -m pip install -r pipeline/requirements.txt
$env:MADINAH_APP = 'D:\path\to\MushafPublisher'
python pipeline/audit.py
python pipeline/book.py
python pipeline/frames.py
python pipeline/lines.py
python pipeline/madinah.py
python pipeline/digital.py
npm.cmd run dev -- --hostname 127.0.0.1 -p 3048
~~~

Open [the local reader](http://127.0.0.1:3048). Run the scripts in order. The last Python step replaces the intermediate preview with the digital edition. Run `python pipeline/digital.py` to refresh the six-day local text cache. Use `python pipeline/reader_html.py` after changing the reader template or header.

## Verification

Run `npm run lint`, `npm run typecheck`, `npm test` and `npm run build`. With the local reader running and Microsoft Edge installed, run `node tests/review-pages.mjs` for page checks. See [progress and limitations](docs/PROGRESS.md) for details on layout and margins.
