# Zippto Night Owl

Night delivery lost ₹631,513 over eight weeks. End the blanket fee waiver and test a smaller paid network. [Read the CFO memo and analysis](NightOwl.pdf) or inspect the [12 answers and SQL](answers.csv).

## Dashboard

Download NightOwl.html and open in a current browser, or run the Streamlit app from the repository root.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Choose Night and select Hyderabad in the city table. The 5,061 orders should show −₹52.14 each. Drill into stores and hours, or reset to compare weeks. The search box supports one city, band, group and week number at a time and returns all six KPIs. It uses keyword matching. The embedded data omits original customer IDs and uses surrogate integers to count repeat buyers. The dashboard starts at launch. Use experiment.csv for intent-to-treat estimates including users without orders.

## Reproduce with Python 3.12

```sh
python -m pip install -r analysis-requirements.txt
python build.py
python report.py
```

build.py downloads the supplied v1.1 archive and checks SHA-256 if raw/orders.csv is absent. Alternatively extract the dataset under raw first. Run clean.sql followed by answers.sql in one DuckDB session for the core results. The build creates economics.csv and hourly.csv with per-order averages, experiment.csv with unrounded results and NightOwl.html from template.html. report.py needs DejaVuSans.ttf and DejaVuSans-Bold.ttf in FONT_DIR or the default Debian font directory. Narrative and forecast are specific to this dataset.

## Walkthrough

- Normalize timestamps before applying the 04:00 boundary. Exact row matching alone misses 2,569 duplicate IDs.
- Night contribution equals 22% of GMV less discounts, plus fees, less rider, packaging and allocated fixed cost. Sum unrounded amounts before averaging. Refunds are attributed to original orders for net GMV and refund rates.
- Allocation creates shared exposure to store volume. Use variable contribution per randomized user to evaluate pricing. The fee test does not randomize access to night delivery.
- Weekly lift and the first-versus-last four week contrast use the same assigned population. The final week interval still permits small effects in either direction.

## Publishing from Windows

Extract the archive to its own folder. With Git and GitHub CLI installed, run ./Publish.ps1 in PowerShell to sign in, create a new public zippto-night-owl repository and push the listed files. It prints the report URL and opens Streamlit Community Cloud. Choose the new repository, branch main, file app.py and public visibility. Verify the deployed URL in a signed-out browser before submitting.
