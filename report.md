# Is Boost incremental?

## CFO memo
**Recommendation: do not quote 3x ROAS as the return Boost creates.** Sales' figure (3.12 in our data) counts every delivered order within 24 hours of a click. Comparing 4 early-launch cities with 5 later ones, the estimated incremental ROAS is 0.46 (95% interval -0.44 to 1.33). Extra orders were +1.8% (-0.5% to +4.1%), which cannot be told apart from zero.

Actions:
1. Report incremental ROAS next to attributed ROAS.
2. Run a holdout test: switch Boost off for a random group before changing prices widely.
3. Test charging for results that are proven to be extra, or a lower click price, since restaurants pay ₹77.7 lakh for an unproven lift.
4. Test targeting new customers rather than people who already order from that restaurant.

## Key numbers
- Delivered GMV ₹44.02 crore; ad spend ₹77.74 lakh; 411 restaurants used Boost.
- CTR 2.29%; 5.24% of clicks led to an order.
- Average order value: ₹573.6 (Boost restaurants) vs ₹573.9 (others).

## Week 21, Kolkata
GMV fell 20.9% (about ₹4 lakh). Android 7.4.0 failed about 64% of UPI payments (normal about 1%), roughly ₹3.3 lakh of lost orders. Version 7.4.1 brought failures to about 2%. Action: alert on payment failure rate by app version, and roll releases out in stages.

## Method and limits
City-level difference-in-differences: weeks 1-8 before, 9-16 after. Pre-launch trends were close (slope gap 0.04% per week for orders, 0.17% for GMV). Only 9 cities, so intervals are wide. Duplicate orders and city spellings were cleaned.
