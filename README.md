# Did Elon Musk's offer change search interest in Twitter?

*Course project, Jönköping University · Platform Economics · 2025*

A difference-in-differences test using monthly Google Trends data for six platforms, from 2019 to 2024.

![Search interest by platform, and how the estimate depends on the comparison group](figures/search_interest.png)

## Findings

- **The headline estimate looks clear.** Compared with five other platforms, search interest in Twitter fell by 14.5 points after April 2022.
- **It does not survive basic checks.** Without TikTok, the estimate shrinks to 3.8 points and is no longer significant. With standard errors clustered by platform, the full estimate is not significant either (p = 0.37).
- **Other platforms "changed" more.** Running the same test on the other five gives larger shifts for four of them, though nothing comparable happened to them in April 2022.

I conclude that these data cannot show that the offer changed search interest. Most of Twitter's visible decline came in 2023 and 2024, after the platform was also renamed X.

## Limits

Google Trends sets each platform's own peak to 100, so levels are not comparable across platforms. Six platforms are also too few for reliable statistical tests.

## What changed since the coursework

The submitted report concluded that the offer had a significant negative effect. Its event-study chart used a fixed band of ±6 points rather than a confidence interval. I replaced it with the checks above, which changed the conclusion.

## Run it

```
pip install -r requirements.txt
python python/search_interest.py
```

Data: [Google Trends](https://trends.google.com/), worldwide monthly searches, downloaded in 2025.

**Author:** Shayan Gharayaghzandi
