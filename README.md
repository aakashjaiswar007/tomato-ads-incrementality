# tomato-ads-incrementality
Are Tomato's Boost ads bringing extra orders? Difference-in-differences analysis, week-21 GMV root cause and a Streamlit dashboard.
# Tomato Ads: is Boost incremental?

India AI Open, Round 2, Data Analyst (Scale).

## Finding
Attributed ROAS is 3.12, but estimated incremental ROAS is 0.46 (95% interval -0.44 to 1.33). The extra orders cannot be told apart from zero.

## Files
- `analysis.py`: data cleaning, basic tests, the 15 business questions, difference-in-differences, week-21 root cause
- `app.py`: Streamlit dashboard with ads team and restaurant views
- `city_week.csv`, `restaurant.csv`: summary data used by the dashboard
- `requirements.txt`: dashboard dependencies

## Run
Analysis (put the dataset CSVs in this folder first):

    pip install duckdb numpy pandas
    python analysis.py

Dashboard:

    pip install -r requirements.txt
    streamlit run app.py

## Choices made
- GMV: item value of delivered orders.
- Attributed order: same customer and restaurant, within 24 hours of a click.
- Weeks: Monday to Sunday, week 1 starts 6 April 2026.
- Duplicate order IDs are counted once and city spellings are standardised.
- Incrementality: 4 early-launch cities against 5 later ones, weeks 1-8 before and 9-16 after.

## Week 21
Kolkata GMV fell 20.9%. Android app 7.4.0 failed about 64% of UPI payments.

## Limits
Only 9 cities, so intervals are wide. Not built yet: AI analyst (`/api/ask`), metric YAML and data dictionary.

Built with AI assistance.
