# Daily LinkedIn hiring-posts search

Finds LinkedIn posts from the past week where recruiters, hiring managers or team leads announce
they are hiring for Sergio's target roles, so he can message the author directly.

## How it runs
- Kiro Crew scheduled agent job **"Job search: LinkedIn hiring posts (daily)"**, every day at 09:15
  (Europe/Madrid), before the 10:00 digest email.
- It drives Sergio's own Chrome through the Kiro Crew `browser` tool (Chrome needs
  `chrome://inspect/#remote-debugging` > "Allow remote debugging" on, and LinkedIn signed in).
  If Chrome is closed or not signed in, it falls back to web search (finds far fewer posts).
- It writes `daily_digests/hiring_posts.md`. `outreach.py` (`hiring_posts_section`) adds that file
  to the 10:00 email while it is less than 7 days old.

## LOCATION FILTER (mandatory, applies to every search and every result)
Allowed locations ONLY:
- **Spain** (any "España / Spain" role that is remote or Spain-wide)
- **Madrid** (on-site, hybrid or remote)
- **Seville / Sevilla** (on-site, hybrid or remote)
- **Remote in Europe / EMEA** (fully remote roles open to candidates in Spain)

Every search term below already includes a location word. When reading results, keep a post ONLY
if its attached job card or post text shows one of the allowed locations. DROP the post if:
- the location is any other city that needs relocation (Barcelona, Valencia, Sitges, Málaga,
  Bilbao, Paris, Milan, London, Lisbon, etc.), unless the post says it is fully remote;
- the location is outside Europe (Brazil, India, US, LatAm, Middle East, etc.);
- no location is shown at all and the post text does not mention Spain, Madrid, Seville,
  Europe or remote. Do not guess.
"Hybrid" is acceptable only for Madrid or Seville.

## Searches (LinkedIn > Posts, Date posted: Past week)
URL pattern: `https://www.linkedin.com/search/results/content/?keywords=<terms>&datePosted=%22past-week%22`
1. `hiring AI Madrid` and `hiring AI Spain remote`
2. `estamos contratando IA Madrid` and `buscamos IA Sevilla`
3. `hiring "key account manager" Madrid OR Sevilla OR "remote Spain"`
4. `buscamos "supply chain" OR "business analyst" OR "operations manager" Madrid OR Sevilla`
5. `hiring ecommerce OR marketplace OR "category manager" Madrid OR "remote Spain"`
6. `hiring "AI product manager" OR "AI program manager" OR "AI adoption" Spain OR "remote Europe"`
7. `Hitachi hiring Madrid OR Sevilla OR Spain`

Keep posts with an attached job (or clear hiring text) for: AI adoption/enablement/transformation,
AI program/product manager, AI consultant, business analyst, operations/strategy, supply chain,
KAM, category/marketplace/eCommerce, and that pass the LOCATION FILTER.
Drop engineering/developer/data-science roles, except Hitachi contacts in Spain (useful for
networking) and AI roles in Seville. Max 15. Never message, connect, like or comment.

## Output line format
`- [<Author>](<profile or people-search link>) - <company> - <role> - <location> - <salary if shown>`
The location field is mandatory and must be one of: Madrid, Seville, Spain (remote), Remote Europe.
