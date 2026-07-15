# Mint Data

## Scraping Take-Home — Regulatory Data

*Web Scraping Developer*

---

## Introduction

Thanks for taking on this take-home. We've designed it to be as close as possible to the day-to-day of the role: we write scrapers for regulatory data across all 50 US states. Here you'll write a scraper for a subset of the New York Code, Rules and Regulations (NYCRR) as an example.

You're provided with a repository that already contains a working reference scraper for California. Your task is to implement another scraper for New York — limited in scope, but otherwise following the same format.

## Objective

Write a scraper for **Title 15 (Motor Vehicles)** of the NYCRR within the attached `regulation-scraper` repository.

- **Home page URL:**
  https://govt.westlaw.com/nycrr/index?__lrTS=20190327201930309&transitionType=Default&contextData=(sc.Default)

- **Title 15 URL:**
  https://govt.westlaw.com/nycrr/Browse/Home/NewYork/UnofficialNewYorkCodesRulesandRegulations?guid=I03a0d260b02611dd831ccd7cddcc2f88&originationContext=documenttoc&transitionType=Default&contextData=(sc.Default)

## Context

When scraping regulatory data, the hierarchical format is important. There are two levels of hierarchy we are trying to capture:

1. **The "regulation unit":** the most granular definition of a single, standalone regulation. They usually have topic-oriented titles like "Electric Vehicle Battery Safety" or "Dealership Requirements".

2. **The "regulation section":** the immediate subsections that comprise a regulation unit. They usually have titles like "Applicability", "Purpose", "Scope", "Testing", "Exemptions", and make up the different sections of a regulation unit.

Here are some general rules of thumb for identifying a RegulationUnit versus a RegulationSection. There are two types of pages in Codes of Regulations: hierarchy pages and content pages.

- **Hierarchy pages** don't have any text content, and just help organize the Code of Regulations. They usually contain subdirectories of other hierarchy pages or content pages.

- **Content pages** actually have text content, and do not contain subdirectories of more pages. They can be seen as "leaf nodes" if you think of the Code of Regulations as a graph. This is where the actual text of the regulations is written.

With this in mind, RegulationUnits and RegulationSections can be defined as the following:

- **RegulationUnit:** any hierarchy page that contains only content pages inside of it (second-to-last level of hierarchy). Links to its nested content pages/RegulationSections (one to many).

- **RegulationSection:** any content page; links to its parent hierarchy page/RegulationUnit.

There are some edge cases for these rules (called out in the Loom videos below) — for the purposes of this exercise, these edge cases can be skipped and not scraped:

- Some content pages may be at different levels of depth.
- Some hierarchy pages contain both content pages and hierarchy pages.

As illustrated in the examples below, the definition of "regulation units" and "regulation sections" varies slightly across different states:

### California

- Example regulation unit:
  https://govt.westlaw.com/calregs/Browse/Home/California/CaliforniaCodeofRegulations?guid=I1237C3A05A0A11EC8227000D3A7C4BC3&transitionType=Default&contextData=%28sc.Default%29#I123DDE235A0A11EC8227000D3A7C4BC3

- Example section:
  https://govt.westlaw.com/calregs/Document/I123DDE235A0A11EC8227000D3A7C4BC3?viewType=FullText&originationContext=documenttoc&transitionType=CategoryPageItem&contextData=(sc.Default)&bhcp=1

- Example repealed/invalid regulation unit/section:
  https://govt.westlaw.com/calregs/Document/I12461B835A0A11EC8227000D3A7C4BC3?viewType=FullText&originationContext=documenttoc&transitionType=CategoryPageItem&contextData=(sc.Default)
  - Note the "[Repealed]" text in the title.

### New York

- Example regulation unit:
  https://govt.westlaw.com/nycrr/Browse/Home/NewYork/UnofficialNewYorkCodesRulesandRegulations?guid=I026c7110b02611dd831ccd7cddcc2f88&originationContext=documenttoc&transitionType=Default&contextData=(sc.Default)

- Example regulation section:
  https://govt.westlaw.com/nycrr/Document/I504e660ecd1711dda432a117e6e0f345?viewType=FullText&originationContext=documenttoc&transitionType=CategoryPageItem&contextData=(sc.Default)

- Example repealed/invalid regulation unit/section:
  https://govt.westlaw.com/nycrr/Browse/Home/NewYork/UnofficialNewYorkCodesRulesandRegulations?guid=Ic0f6f040b1c711dd9fb3cdc96a8a111e&originationContext=documenttoc&transitionType=Default&contextData=(sc.Default)
  - Note the "(Repealed)" text in the title.

We highly recommend examining the data thoroughly before attempting to write the scraper. Check out these Loom videos for additional context:

- Identifying RegulationUnits and RegulationSections: **[Video link]**
- Edge cases when identifying RegulationUnits and RegulationSections: **[Video link]**
  - Reminder: these edge cases can be skipped/not scraped.

## Specifications

- The scraper should ingest all regulations in **Title 15 (Motor Vehicles)** of the NYCRR with the correct statuses (marking REPEALED / no-longer-in-effect regulations where needed).
  - This should work out to ~100 regulation units and likely ~1,000 regulation sections.

- The scraper should follow the same template as the existing California scraper implementation (except limited to just Title 15 instead of the entire Code of Regulations).

- Each regulation should output the following:
  - 1 RegulationUnit
  - ≥ 1 RegulationSections, with correctly ordered indices

- Code changes should be limited to `src/regulation_scraper/scrapers/new_york_todo`

- There are some interesting edge cases in the NYCRR — they are called out in the Loom videos above and can be skipped for the purposes of this exercise.

## Resources

- `regulation-scraper` located at `src/regulation_scraper
- Example California scraper: `src/regulation_scraper/scrapers/california.py`
- Schema definitions: `src/regulation_scraper/schemas/regulation.py`

## Example JSON output from the California scraper

### RegulationUnit

```json
{
  "id": "7bac4261-f6ef-422e-9b34-a3dfc30f82b2",
  "state": "California",
  "link": "https://govt.westlaw.com/calregs/Browse/Home/California/CaliforniaCodeofRegulations?guid=I1237C3A05A0...",
  "external_reference_id": "T. 2, D. 1, Ch. 2, Subch. 1, Art. 1",
  "name": "Article 1. General",
  "status": "active",
  "hierarchy": [
    "Title 2. Administration",
    "Division 1. Administrative Personnel",
    "Chapter 2. Board of Administration of Public Employees' Retirement System",
    "Subchapter 1. Employees' Retirement System Regulations",
    "Article 1. General"
  ]
}
{
  "id": "1dbb137a-4e81-4295-94ca-844b3172ddf0",
  "state": "California",
  "link": "https://govt.westlaw.com/calregs/Browse/Home/California/CaliforniaCodeofRegulations?guid=I126674C05A0...",
  "external_reference_id": "T. 2, D. 1, Ch. 2, Subch. 1, Art. 1.5",
  "name": "Article 1.5. Plan Qualification Requirements for the Public Employees' Retirement Fund",
  "status": "active",
  "hierarchy": [
    "Title 2. Administration",
    "Division 1. Administrative Personnel",
    "Chapter 2. Board of Administration of Public Employees' Retirement System",
    "Subchapter 1. Employees' Retirement System Regulations",
    "Article 1.5. Plan Qualification Requirements for the Public Employees' Retirement Fund"
  ]
}
{
  "id": "87416ad7-68ae-4606-b18e-05b0a5f1236b",
  "state": "California",
  "link": "https://govt.westlaw.com/calregs/Browse/Home/California/CaliforniaCodeofRegulations?guid=I1129F38005A0...",
  "external_reference_id": "T. 2, D. 1, Ch. 2, Subch. 1, Art. 2",
  "name": "Article 2. Administration",
  "status": "active",
  "hierarchy": [
    "Title 2. Administration",
    "Division 1. Administrative Personnel",
    "Chapter 2. Board of Administration of Public Employees' Retirement System",
    "Subchapter 1. Employees' Retirement System Regulations",
    "Article 2. Administration"
  ]
}
```

### RegulationSection

```json
{
  "id": "8e7835a8-9067-42e6-9727-0aedea21d8a6",
  "state": "California",
  "link": "https://govt.westlaw.com/calregs/Document/I12A6D9235A0A11EC8227000D3A7C4BC3?originationContext=d...",
  "external_reference_id": "2 CCR § 554",
  "name": "§ 554. Election of Board Members.",
  "status": "active",
  "content": "2 CCR § 554\n\n**§ 554. Election of Board Members.**\n\n[Currentness](#co_anchor_IFCB3C320F2F611...",
  "unit_id": "87416ad7-68ae-4606-b18e-05b0a5f1236b",
  "index": 1,
  "references": [],
  "media_links": [],
  "metadata": {}
}
{
  "id": "4c0567f4-12ec-4fb0-8082-7ce1a92e370a",
  "state": "California",
  "link": "https://govt.westlaw.com/calregs/Document/I12B0C4335A0A11EC8227000D3A7C4BC3?originationContext=d...",
  "external_reference_id": "2 CCR § 554.1",
  "name": "§ 554.1. Agency Responsibilities in Active Member Elections.",
  "status": "active",
  "content": "2 CCR § 554.1\n\n**§ 554.1. Agency Responsibilities in Active Member Elections.**\n\n[Currentness](#co_...",
  "unit_id": "87416ad7-68ae-4606-b18e-05b0a5f1236b",
  "index": 2,
  "references": [],
  "media_links": [],
  "metadata": {}
}
```
