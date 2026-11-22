# Hotel Revenue Analysis

An interactive revenue dashboard built on **119,386 real hotel bookings** (public dataset, a city hotel and a resort hotel in Portugal, arrivals Jul 2015 – Aug 2017).

**Live dashboard:** open `index.html`, or the GitHub Pages link of this repository.

![Overview](images/overview.png)

## What it covers

| Page | Questions it answers |
|---|---|
| Overview | How did revenue, room nights, ADR and cancellations move year on year (like-for-like)? What would I do about it? |
| Pace & lead time | How early does demand arrive? How does cancellation risk change with lead time? Is there a weekend rate premium? |
| Segments & channels | Which segments and channels bring volume vs rate? Where do guests come from? |
| Cancellations | Which segment / lead-time combinations cancel most, and where should deposits and overbooking differ? |

## Key findings

- **Growth came from volume and rate:** like-for-like (Sep–Jun) room revenue +35%, room nights +17%, ADR +15%. Cancellations also rose (34.7% → 38.8%) and lead time stretched (62 → 81 days).
- **Direct beats OTA per booking:** Online TA brings 51% of room nights at ADR 114 with 39% cancellations; Direct brings 12% at ADR 123 with 16% cancellations, before OTA commission.
- **Cancellation risk rises with lead time:** 9% for bookings made 0–7 days out, 46% at 91–180 days, 74% beyond a year. Overbooking and deposit rules should differ by lead-time band.
- **Demand arrives late:** only 47% of final room nights are on the books 90 days out, 73% at 30 days.
- **Groups:** 61% cancellation at the lowest ADR (75).
- **Data-quality flag:** non-refundable bookings show ~100% cancellation, which is not credible; flagged rather than acted on.

## Method

- **Cleaning:** removed 1 negative-ADR record, 1 extreme-ADR record (5,400) and 2 rows with an undefined segment.
- **Room revenue** = ADR × nights of non-cancelled stays, assigned to the month of each stayed night.
- **Like-for-like:** headline KPIs compare Sep–Jun of both years, because City Hotel data for Jul–Aug 2015 is incomplete in the source.
- **Not included:** occupancy and RevPAR, because the dataset has no room inventory.

## How it's built (Microsoft Power BI)

- **Power Query:** load `data/hotels.csv`, filter the bad records, build the arrival date, nights, booking date and lead-time band, then expand each kept booking into one row per stayed night.
- **Model:** a Date table related to stay dates and arrival dates.
- **DAX measures:** Room Revenue, Room Nights, ADR, Cancellation Rate, Avg Lead Time, Avg LOS, last-year versions with `SAMEPERIODLASTYEAR`, and an on-the-books % measure for the booking curve.
- **Pages:** Overview, Pace & lead time, Segments & channels, Cancellations.

The live page is a web view of the same numbers, so it opens without Power BI.

## Data source

Nuno Antonio, Ana de Almeida, Luis Nunes (2019). *Hotel booking demand datasets.* Data in Brief, 22, 41–49. https://doi.org/10.1016/j.dib.2018.11.126
Copy used: TidyTuesday 2020-02-11 (`hotels.csv`).

*Personal portfolio project by Khaled Elgendy. Not connected to any employer, and no employer data is used.*
