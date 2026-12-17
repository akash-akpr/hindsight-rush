# Category audit, 2026-12-17

An audit of all 108 categories in `config/categories.json` on three questions:

1. Are there enough categories that nobody sees a repeat within 7 days?
2. Are the answers accurate? Does the game accept what a player would reasonably type?
3. Can an average person guess at least something in each category?

How it was checked:

- **Repeats.** Ran the page's real `dailySet()` code from `src/index.html` for 400 days from 2026-12-01.
- **Accuracy.** Ran about 4,000 likely guesses through the page's real `match()` function against each category's built answer list in `data/prompts.json`, then reviewed every miss by hand.
- **Ticker lists.** Ran checks over the whole ticker pool for the ticker and IPO categories.

Nothing in the config was changed. This report is a to-do list.

## Bottom line

| Question | Verdict | Headline |
| --- | --- | --- |
| 1. No repeats within 7 days | **Pass** | Over 400 days, no category repeated within 7 days. The shortest gap was 8 days, the median 20. There are 108 categories (101 themed and 7 letter rounds), not about 120. |
| 2. Accurate answers | **Needs work** | Two matcher gaps cause misses in almost every category. Warner Bros. Discovery and Paramount aren't in the pool. Restaurant chains has an empty no-stock list. "Went public in the 2020s" misses about 100 tickers the game already has. Many categories miss one or more of a player's top-5 guesses. |
| 3. Easy enough for an average person | **Mixed** | About 19 categories are niche, and 71 days a year have 2 or more of them. In about 15 categories, at least as many famous brands are private or listed abroad as there are answers, so players keep hearing "not a US-listed stock". |

If you only do five things:

1. **Fix the matcher** (section 3). Two small changes in `match()` fix dozens of misses across all categories.
2. **Decide on Warner Bros. Discovery and Paramount Skydance** (section 4.1). Without them, Movies, Famous characters, News and Streaming each miss their most obvious answers.
3. **Fill the no-stock list for Restaurant chains.** Chick-fil-A, Subway and Dunkin' are top guesses and currently get a plain "not on the list".
4. **Backfill "Went public in the 2020s" and "Tickers that spell words"** from tickers already in the pool (section 4.2). This is mechanical and needs no new price data.
5. **Cap niche categories at one per day** (section 6), or move them to a separate hard mode.

---

## 1. Repeats: pass

Simulated with the page's own `dailySet()`, `EPOCH = 2026-12-01`, `GAP = 7`, 400 days:

| Check | Result |
| --- | --- |
| Same category twice on one day | 0 days |
| Category repeated within 7 days | 0 times |
| Gap between plays (shortest, median, longest) | 8, 20 and 59 days |
| Categories never played | none |
| Days until every category has had a turn | 37 |
| Plays per category over 400 days | 13 to 24 |
| Days with 2 or more letter rounds | 9 of 400 (never 3) |

There is headroom. With 108 categories and 5 a day, the window can be longer:

| `GAP` | Shortest gap | Median | Longest |
| --- | --- | --- | --- |
| 7 (now) | 8 | 20 | 59 |
| 14 | 15 | 20 | 51 |
| 18 | 19 | 21 | 37 |
| 20 | 21 | 21 | 29 |

`GAP = 14` (no repeat within two weeks) is a safe change. Changing `GAP` or any category id reshuffles the schedule for every date, including days already played since 12-01. Do it before the game gets more players, or accept that past days change.

## 2. Same-day near-duplicates

Some categories share most of their answers. When two of them land on the same day, the player can reuse the same answers. This happens on 47 of 400 days.

| Pair | Shared answers |
| --- | --- |
| Sauces & spices / The pantry | 10 of 11 (91%) |
| Snacks & candy / The pantry | 11 of 14 (79%) |
| Snacks & candy / Sauces & spices | 8 of 11 (73%) |
| Apps on your phone / Social media | 10 of 15 (67%) |
| Breakfast / Coffee & tea | 9 of 14 (64%) |
| Sauces & spices with Thanksgiving, Founded before 1900, or Famous mascots | 7 of 11 each |
| Movie studios & cinemas / Famous characters | 8 of 13 |
| Brands at the ballpark / Super Bowl Sunday | 13 of 25 |

The packaged-food giants (General Mills, Kraft Heinz, Conagra, Campbell's, Smucker's, Hormel, McCormick, PepsiCo, Mondelez) answer nearly every food category. Options:

- Merge Sauces & spices into The pantry, or rebuild it around brands only it has.
- Mark the food categories as a group, and pick at most one food category per day in `dailySet()`.

## 3. Matcher gaps (fix these first)

`match()` in `src/index.html` has two gaps that turn correct or reasonable guesses into "not on the list".

**3a. No-stock brands get no prefix matching.** Companies match on a unique prefix of 4 or more characters, but the `no_stock` list needs an exact match or a near typo. The no-stock lists use full names, and players type the short form:

| Player types | No-stock entry | Result now |
| --- | --- | --- |
| Yankees | New York Yankees | not on list |
| Kaiser, Blue Cross | Kaiser Permanente, Blue Cross Blue Shield | not on list |
| Bass Pro | Bass Pro Shops | not on list |
| Mercedes, VW | Mercedes-Benz, Volkswagen | not on list |
| Fenty, Huda | Fenty Beauty, Huda Beauty | not on list |
| Luckin | Luckin Coffee | not on list |
| Monster (Getting hired) | Monster.com | not on list |
| Ace | Ace Hardware | not on list |
| Jet's Pizza | Jet's | not on list |
| Luxottica | EssilorLuxottica | not on list |

Fix: apply the same unique-prefix rule to `NOSTOCK`, in both directions. Also add short forms such as "VW" and "Bass Pro", since no-stock entries under 4 characters skip fuzzy matching.

**3b. A guess that extends a key fails.** If the player types more than the key, nothing matches. The prefix check only works when the guess is shorter than the key, and the typo tolerance is 1 or 2 characters.

| Player types | Key that exists |
| --- | --- |
| Diet Coke, Coke Zero | coke |
| Coors Light, Miller Lite | coors (no "miller" alias at all) |
| Xfinity Mobile, Spectrum Mobile, Verizon Fios, Verizon Wireless | xfinity, spectrum, verizon |
| Geico gecko, Duolingo owl, "google it" | gecko, duolingo, google |
| Clorox wipes, Crest Whitestrips, Ninja Foodi, Quest bars | clorox, crest, ninja, quest |
| Xbox Series X, Super Mario, Bart Simpson | xbox, mario, simpsons |
| Mountain Dew Kickstart, Arizona Iced Tea | mountain dew, arizona |

Fix: if no exact match is found, accept the longest key of 4 or more characters that the guess starts with, followed by a space. If it is a no-stock key, return no-stock. Watch for false hits such as "american eagle" against an "american" key. Use the longest key and keep the uniqueness rule.

Small related gap: "The Rule says 'like google it' or 'Venmo me'", but neither phrase is an alias.

## 4. Accuracy: what's missing

### 4.1 Missing from the whole pool

These tickers are in no category, and several categories need them:

| Company | Needed by | Note |
| --- | --- | --- |
| **Warner Bros. Discovery** (WBD) | Movies (Warner Bros., DC, HBO, New Line), Famous characters (Batman, Superman, Bugs Bunny, Scooby-Doo, Harry Potter, Tom and Jerry), News (CNN), Streaming (Max, HBO, TNT, TBS, Discovery, HGTV, Food Network), Pro sports (TNT) | **Verify its status first.** Netflix agreed in Dec 2025 to buy the studios and HBO Max, and Paramount made a rival bid. The answer may now belong under NFLX or a Discovery spin-off. |
| **Paramount Skydance** (PSKY) | Movies (Paramount, Nickelodeon), Characters (SpongeBob, Dora, Garfield, TMNT, Star Trek), News (CBS News, 60 Minutes), Streaming (Paramount+, CBS, MTV, Comedy Central, BET, Pluto), Super Bowl (CBS), Thanksgiving (CBS game) | One of the Big Five studios, and missing everywhere. |
| Roku (ROKU) | Streaming, Gadgets, Advertising | |
| Madison Square Garden Sports (MSGS) | Pro sports (Knicks, Rangers) | The pool has MSGE (the arena), not the teams. |
| Victoria's Secret (VSCO) | Retail stores, At the mall, Clothing, A color in the name ("Pink") | |
| IHG (Holiday Inn) | Airlines, cruises & hotels, Road trip stops, Made in Europe | |
| National Grid (NGG) | The power company (NY and MA bills), Made in Europe | |
| Fiserv (Clover) | Ways to pay | |
| Owens Corning, Allegion (Schlage), Sleep Number, MillerKnoll (Herman Miller), Prestige Consumer Healthcare (Clear Eyes, Dramamine, Monistat, Comet) | Hardware, Furniture, Medicine cabinet, Cleaning | |
| Nathan's Famous (NATH), Utz (UTZ), Flowers Foods (Wonder, Nature's Own, Dave's Killer Bread), First Watch (FWRG) | Ballpark, Snacks, Breakfast, Restaurant chains | |
| EchoStar (Dish, Boost Mobile, HughesNet, Sling), Altice USA (Optimum) | Phone & internet, Streaming | |
| STMicro (STM), CRH, BNY (BK), Empire State Realty (ESRT), iQIYI, Miniso, Dolby, Starz, Olaplex, Allbirds, Children's Place, Expeditors, Beachbody | Chips, Europe, Wall Street, Landlords, China, Movies, Beauty, Sneakers, Back to school, Shipping, Fitness | |

### 4.2 Backfill from tickers already in the pool (no new prices needed)

**Went public in the 2020s.** 110 tickers in the pool first traded in 2020 or later, but this category doesn't list them. By the rule ("IPO, direct listing, SPAC or spin-off"), most of them count. Clear cases:

- Albertsons, Carrier, Otis, Warner Music, Li Auto, XPeng, KE Holdings, Academy Sports, C3.ai, Asana, JFrog, Corsair, QuantumScape, MP Materials, Opendoor, Shift4, Vital Farms, Root, PubMatic, Blue Owl, Reynolds, Beam Therapeutics, Rush Street
- Krispy Kreme (re-IPO, like Arm), Petco (re-IPO), Sweetgreen, Portillo's, Oatly, Vita Coco, Zevia, Honest Company, Torrid, Traeger, Arhaus, Brilliant Earth, Black Rifle Coffee, Westrock Coffee
- Nubank, Marqeta, Payoneer, Remitly, dLocal, Flywire, Sezzle, ZipRecruiter, First Advantage, Coursera, Compass, UWM, loanDepot, Hippo, Clover Health, Alignment Health
- ChargePoint, EVgo, Shoals, Array, Fluence, NuScale, Nano Nuclear, Talen (relisted), Lithium Americas (2023 split), Polestar, VinFast, Lotus, ZIM
- Driven Brands, Playtika, Mytheresa, Taboola, Teads, Genius Sports, Sportradar, Freshworks, AppLovin, Lucky Strike (Bowlero SPAC), GlobalFoundries, DigitalOcean, Bakkt, IREN, Cipher, Planet Labs, BlackSky, Redwire, Intuitive Machines, SoundHound, BigBear.ai, GXO, Zegna, Frontier Airlines, Reservoir Media
- Spin-offs: Haleon, GE HealthCare, Bausch + Lomb, Nextracker, MSG Entertainment, Sphere, Brookfield Asset Management, Lionsgate (new LION, stretch)
- **2025 listings the category never picked up:** Karman, Voyager, Firefly, Bullish, Gemini, Netskope, JBS (US listing), Qnity, Magnum Ice Cream Company, WeightWatchers (relisted, stretch)

The full list is reproducible: tickers whose first trading day in `data/prompts.json` is after 2020-01-10 and that aren't in `ipo-2020s`. Leave out tickers whose early history belongs to a shell or an older listing (Hertz, LATAM, Nebius, LiveWire). Also mark SanDisk as a stretch, the same as Arm: it was public until 2016.

Nearby trap, which the game already handles correctly: players will type Uber, Lyft, Zoom, Pinterest, Peloton, Chewy and Beyond Meat, which all listed in 2019. Consider adding them to the no-stock-style "close but no" message, or adding a line to the rule.

**Tickers that spell words.** Pool tickers that are plain English words but aren't accepted: **COST** (Costco), **COIN** (Coinbase), **SNAP**, **RUN** (Sunrun), **PLUG**, **POST**, **GAP**, **PEP** (PepsiCo), **OWL** (Blue Owl), **TRIP** (Tripadvisor), **JACK** (Jack in the Box), **CALM** (Cal-Maine), **DECK** (Deckers), **FIVE** (Five Below), **FOUR** (Shift4), **FIG** (Figma), **FLY** (Firefly), **JAZZ**, **OUT** (Outfront), **RIOT**, **SAIL** (SailPoint), **LINE** (Lineage), **LION** (Lionsgate), **MAN** (Manpower), **MET** (MetLife), **PEG** (PSEG), **SUN** (Sunoco), **WEST** (Westrock), **COCO** (Vita Coco), **AIR** (AAR), **ARE** (Alexandria), **EYE** (National Vision), **HUT** (Hut 8), **GILD** (Gilead), **RAVE**, **RELY** (Remitly), **SKIN**, **MAC** (Macerich), **MAR** (Marriott), **CENT** (Central Garden), **DIN** (Dine Brands), **ELF** (e.l.f.), **LAD** (Lithia), **LOT** (Lotus), **LUXE**, **SAP**, **ZIP**, **STUB** (StubHub), **AXON**, **FANG** (Diamondback), **LOCO** (El Pollo Loco), **VALE**, **CAVA**, **DELL**, **META**, **CUBE** (CubeSmart), **REAL** (RealReal), **BURL** (Burlington), **NEE** (NextEra), **LEE**. That is about 60 more. COST, COIN, SNAP and GAP are the ones players will try first.

**One-letter tickers.** Complete as far as I can tell. K (Kellanova, bought by Mars) and X (U.S. Steel, bought by Nippon Steel) are correctly gone. Re-check after any 2026 listings.

### 4.3 Per category

Each line lists the obvious **public answers that don't count** (these are the accuracy problems) and **private or foreign brands to add to `no_stock`**, so the player hears "isn't a US-listed stock" instead of "not on the list". ★ marks a miss on what is likely a top-5 guess. Ticker hints are for market-data. Anything marked *verify* depends on a 2025–26 deal I couldn't confirm.

#### Food and drink

- **Restaurant chains.** ★ `no_stock` is empty. Add Chick-fil-A, Subway, Dunkin', In-N-Out, Panera, Five Guys, Arby's, Sonic, Buffalo Wild Wings, Whataburger, Raising Cane's, Panda Express, Little Caesars, Waffle House, Culver's, Jersey Mike's, Jimmy John's, White Castle, Red Lobster, Golden Corral, P.F. Chang's, Carl's Jr./Hardee's, Qdoba, Cinnabon, Auntie Anne's, Crumbl and Denny's (*verify*: taken private 2025?). Public answers that don't count: ★ Dairy Queen (BRK-B), ★ Krispy Kreme (DNUT, in pool), Yum China, BJ's Restaurant (BJRI, in pool), First Watch, Arcos Dorados. Missing Darden aliases: LongHorn works, but Ruth's Chris, Capital Grille, Yard House and Cheddar's don't.
- **Things to drink.** ★ Diet Coke and Coke Zero (see 3b). Public, missing: Minute Maid and Simply (KO), BodyArmor, Core Power, Fairlife, Powerade, Gold Peak (KO), Capri Sun and Kool-Aid (KHC), V8 (CPB), Sunkist, Schweppes, Hawaiian Punch and Yoo-hoo (KDP), Pure Leaf, Lipton, Rockstar, Muscle Milk and poppi (PEP), Alani Nu (CELH), NOS and Bang (MNST), Baileys (DEO), Miller (TAP alias), Premier Protein (BRBR). Missing `no_stock`: White Claw, Tito's, Bacardi, Patrón, Grey Goose, Jameson, Absolut, Hennessy, Jim Beam, Maker's Mark, Fireball, Yuengling, Pabst, Arizona, Fiji, Evian, Perrier, San Pellegrino, Liquid Death, Tropicana, Ocean Spray, Sunny D.
- **Snacks & candy.** ★ Ruffles, SunChips, Funyuns, Smartfood, PopCorners, Stacy's, Rold Gold (PEP aliases). Wheat Thins, Triscuit, Teddy Grahams, Nutter Butter, Fig Newtons, belVita (MDLZ). Gushers, Fruit Roll-Ups, Chex Mix, Gardetto's (GIS). Pirate's Booty, SkinnyPop, York, Almond Joy, Payday, Whoppers (HSY). Milano (CPB). Ding Dongs (SJM). Utz (not in pool). Missing `no_stock`: Mars brands (Twix, Milky Way, 3 Musketeers, Starburst, Dove, Orbit, Extra, Life Savers), Pop-Tarts and Rice Krispies Treats (Mars after Kellanova), Takis, Haribo, Trolli, Nerds, Airheads, Jack Link's, Little Debbie (already listed), Peeps, Jelly Belly, Ferrero Rocher, Entenmann's.
- **Breakfast.** Public, missing: Nature Valley, Bisquick, Toaster Strudel, Golden Grahams (GIS), Clif (MDLZ), Bob Evans (POST), Simply and Minute Maid (KO), Fairlife, Applebee's (DIN alias), Wendy's, Burger King, Jack in the Box, First Watch, Flowers Foods (Dave's Killer Bread, Nature's Own, Wonder; not in pool). Missing `no_stock`: Yoplait (General Mills sold US yogurt in 2025), Thomas', Sara Lee, Entenmann's, Kashi, Johnsonville, Country Crock, Land O'Lakes, Einstein Bros, Peet's, Caribou, Bojangles, Sonic, Whataburger, Hardee's, Perkins.
- **The frozen aisle.** Public, missing: Gardein, Alexia, Healthy Choice, Hungry-Man, Van de Kamp's, Evol (CAG), Green Giant (BGS), Cool Whip and Smart Ones (KHC), Cascadian Farm (GIS), Dairy Queen (BRK-B). Missing `no_stock`: Tombstone, Jack's, Stouffer's, Edy's/Dreyer's, Halo Top, Blue Bunny, Turkey Hill, Drumstick, MorningStar Farms, Impossible, Gorton's, Marie Callender's pies (it's CAG, so make it an alias instead).
- **Sauces & spices.** Public, missing: Miracle Whip and Claussen (KHC), Wish-Bone, Frontera and Vlasic (CAG), Marzetti (the former Lancaster Colony), Annie's (GIS), Spice Islands (BGS). Missing `no_stock`: Tapatío, Valentina, Texas Pete, Louisiana Hot Sauce, Crystal, Ken's, Newman's Own, Goya, Morton. Add "sriracha" as an alias for Huy Fong. See section 2 about merging this with The pantry.
- **The pantry.** ★ Velveeta, Easy Mac. Public, missing: Old El Paso, Betty Crocker, Bisquick, Progresso (GIS), Green Giant and B&M (BGS), Swiss Miss, Hunt's, La Choy, Duncan Hines, Log Cabin (CAG), Pacific Foods and Swanson (CPB), Quaker and Near East (PEP), Zatarain's (MKC), Lipton soup (UL), Hershey's syrup (HSY), Planters (HRL). Missing `no_stock`: Ragú, Bertolli, Ronzoni, Bush's, StarKist, Bumble Bee, Chicken of the Sea, Maruchan, Cup Noodles, Top Ramen, Welch's, Domino Sugar, Del Monte, Wesson, Mazola, Carnation, Nesquik.
- **Coffee & tea.** Public, missing: Café Bustelo (SJM), Costa (KO), Snapple (KDP), Brisk (PEP), Black Rock Coffee (2025 IPO), Hamilton Beach (HBB, in pool), KitchenAid (WHR). Missing `no_stock`: Nescafé, Coffee-mate, illy, Chock full o'Nuts, Eight O'Clock, Bigelow, Yogi, Tazo, International Delight.
- **Meat, milk & eggs.** Public, missing: ★ Hebrew National and Gardein (CAG), Nathan's (not in pool), Bob Evans (POST), Farmland, Armour and Cook's (SFD), Wright and Hillshire (TSN, check), Lactaid (KMB), kefir (alias for Lifeway). Missing `no_stock`: Danone (Activia, Silk, So Delicious), Lactalis (Stonyfield, Siggi's, Galbani, Polly-O), Johnsonville, Hood, Kerrygold, Babybel, Laughing Cow, Fage, Impossible, MorningStar, Dietz & Watson.
- **Dessert.** Public, missing: Shake Shack, See's Candies (BRK-B), Chips Ahoy, Nutter Butter, Nilla, Honey Maid (MDLZ), Reese's and Kit Kat (HSY aliases), Rocky Mountain Chocolate (RMCF, in pool). Missing `no_stock`: ★ Dunkin', Edy's, Halo Top, Carvel, TCBY, Pinkberry, Culver's, Sonic, Godiva, Lindt, Ghirardelli, Keebler.
- **Pizza night.** Aliases: "BJ's", "CPK", "Wing Street" (YUM). Public, missing: Celeste (CAG), Pizza Rolls (GIS, check). Missing `no_stock`: Cici's, Godfather's, Donatos, Pizza Ranch, Uno, Giordano's, Lou Malnati's, Shakey's, Jack's, Stouffer's, Hot Pockets, Amy's, Grubhub, Slice.
- **Thanksgiving dinner.** ★ NBC (CMCSA): the Macy's parade and the dog show air on NBC. CBS (the Lions game; PSKY, see 4.1). Public, missing: Pepperidge Farm stuffing and Swanson broth (CPB), Philadelphia (KHC), Bisquick and Progresso (GIS), Green Giant and Crisco (BGS), Birds Eye and Pam (CAG), Hellmann's and Knorr (UL), Cracker Barrel, Amazon, KitchenAid, Pepto-Bismol (PG). Missing `no_stock`: Dallas Cowboys, Detroit Lions, Honeysuckle White, Perdue, Edwards, Mrs. Smith's, Idahoan.
- **Super Bowl Sunday.** Public, missing: CBS (PSKY), Tubi (FOXA), Peacock (CMCSA), Taco Bell (YUM alias), Heinz, Gatorade, Miller Lite and Coors Light (3b), Michelob, Pacifico, Truly and Twisted Tea (SAM), Reese's (HSY), Oreo (MDLZ), Tide (PG), car advertisers (Toyota, Ford, GM, Jeep), carriers (Verizon, T-Mobile, AT&T), DoorDash, Uber Eats, GoDaddy, TurboTax, H&R Block, Rocket Mortgage, ESPN Bet, BetMGM, Caesars, Sony TVs, Walmart, Costco. The rule includes "ads", so the list is wide open at only 25 answers. Missing `no_stock`: State Farm, Liberty Mutual, Pringles, Cheez-It, Hooters, Squarespace.
- **At the gas station.** Public, missing: beer, which is a top guess (Budweiser, Bud Light, Coors, Miller, Modelo, Corona, Natural Light, Busch, Twisted Tea, Steel Reserve); water (Dasani, Smartwater, BodyArmor, Powerade from KO; Aquafina from PEP; Poland Spring and Pure Life from PRMB); Advil (HLN), Tylenol (KMB), Trojan (CHD), ICEE (JJSF), Planters (HRL), NOS and Bang (MNST), Ghost (KDP), Alani Nu (CELH), NJOY (MO), Velo (BTI), Red Man (PM). Missing `no_stock`: Mars candy (M&M's, Snickers, Twix, Skittles, Starburst, Combos), Slurpee and Big Bite (7-Eleven).

#### Shopping and stores

- **Retail stores.** Only 22 answers for one of the easiest categories. Public, missing: Petco, Tractor Supply, Dick's, Academy, Williams-Sonoma, Pottery Barn, Gap, Old Navy, AutoZone, O'Reilly, Advance Auto, Sherwin-Williams, Sally Beauty, Kay and Zales (SIG), Boot Barn, Floor & Decor, Sprouts, Albertsons and Safeway, Apple Store, Whole Foods (AMZN), Victoria's Secret (not in pool), Foot Locker (DKS), Office Depot (*verify*: taken private 2025?). Missing `no_stock`: Walgreens and Nordstrom (both private since 2025), Rite Aid, Sephora, Aldi, Trader Joe's, Publix, H-E-B, Meijer, Menards, Ace, Hobby Lobby, Michaels, IKEA, PetSmart, Bass Pro, REI, Harbor Freight, Barnes & Noble, Staples, JCPenney, Big Lots, Joann, Party City.
- **At the mall.** Public, missing: Victoria's Secret, Foot Locker (DKS), Coach and Kate Spade (TPR), Michael Kors (CPRI), GameStop, Ulta, Yankee Candle (NWL), Famous Footwear (CAL), DSW (DBI), Children's Place, Williams-Sonoma, Pottery Barn, See's Candies, Orange Julius (BRK-B), Vans (VFC). Missing `no_stock`: Hot Topic is there, but Box Lunch, PacSun, Aéropostale, Express, Lush, Chico's, Loft, Ann Taylor, Talbots, J.Crew, Sunglass Hut, LensCrafters, Panda Express, Chick-fil-A, Wetzel's, Mrs. Fields, Cold Stone and Lego Store are not.
- **Shopping online.** Public, missing: ★ Facebook Marketplace (META), Instacart (CART, in pool), Best Buy, Home Depot, Lowe's, Nike, Apple, Macy's, Kohl's, Ulta, GameStop, QVC/HSN, Newegg, 1-800-Flowers, Harry & David, Net-a-Porter (LUXE), Rent the Runway, BarkBox, Grove, Hims, Depop (*verify*: bought by eBay 2025?). Missing `no_stock`: Mercari, OfferUp, Craigslist, Whatnot, StockX, GOAT, ASOS, Fashion Nova, Farfetch.
- **Grocery stores.** Mostly fine. Add the missing Kroger and Albertsons banners as aliases (Pick 'n Save, Food 4 Less, Fry's, Dillons, Carrs, Haggen). Missing `no_stock`: Winn-Dixie, Giant Eagle, Schnucks, Stater Bros, Smart & Final, Market Basket, Price Chopper, Tops, H Mart, The Fresh Market, Fresh Thyme.
- **Clothing & shoe brands.** Missing `no_stock`: ★ Adidas, Puma, New Balance, Zara, H&M, Uniqlo, Patagonia, Shein, Gucci, Louis Vuitton, Skechers (private since 2025), Carhartt, J.Crew, Dr. Martens, Ray-Ban, Oakley. Only Supreme is listed now. Public, missing: Victoria's Secret, Steve Madden, Torrid, Lands' End, Allbirds, Gildan, Merrell and Saucony (WWW), Brooks (BRK-B), Foot Locker. *Verify:* Guess and Hanes may have been bought.
- **Sneakers.** Public, missing: Birkenstock, Allbirds, Journeys (GCO), Shoe Carnival, Zappos (AMZN), Keds (DBI). Missing `no_stock`: Finish Line, JD Sports, StockX, GOAT, Lacoste, Dr. Martens, Clarks.
- **Luxury & jewelry.** Public, missing: high-end car brands under their parents (Maserati to STLA, Cadillac to GM, Lexus to TM, Lincoln to F), Waldorf Astoria (HLT), St. Regis (MAR), Tom Ford (EL alias), Stuart Weitzman (CAL). Missing `no_stock`: LVMH, Kering, Richemont, Swatch, Versace (now Prada's), YSL, Tag Heuer, Breitling, Audemars Piguet, Moncler, Bottega Veneta, Four Seasons, David Yurman, Pandora, Swarovski, Montblanc.
- **Furniture & home decor.** Public, missing: ★ Sleep Number, Shaw (BRK-B), Nebraska Furniture Mart (BRK-B), Herman Miller, Knoll and Design Within Reach (MLKN), Steelcase, HNI, Overstock and Bed Bath & Beyond (BBBY), 1stDibs, Kirkland's. Missing `no_stock`: Serta, Simmons, Nectar, Tuft & Needle (check whether it's an SGI alias), Pier 1, At Home.

#### Home

- **Under the kitchen sink.** Public, missing: Cheer, Era, Ivory, Joy, Dreft and Magic Eraser (PG), Seventh Generation (UL), Comet (Prestige, not in pool), Shark (SN), Grove. "Clorox wipes" falls under 3b. Missing `no_stock`: all, Purex, Snuggle, Shout, Resolve, Spray 'n Wash, Bar Keepers Friend, Zep, Goo Gone, Bissell, Hoover, Dyson, Libman, O-Cedar.
- **In your kitchen.** Public, missing: Black+Decker (SWK), Viking (Middleby), KitchenAid (WHR, check), Ninja Foodi (3b). Missing `no_stock`: Pyrex, Instant Pot, Cuisinart, Conair, All-Clad, T-fal, Nespresso, De'Longhi, Frigidaire, Thermador, Miele, Zwilling, Stanley, Thermos, Weber, NutriBullet.
- **The hardware store.** Public, missing: ★ Owens Corning, Schlage (Allegion), Hansgrohe and Brizo (MAS), Cub Cadet, Troy-Bilt, Irwin and Mac Tools (SWK), Rubbermaid (NWL), Spectracide (SPB), Liquid Nails (PPG), York (JCI), JELD-WEN, LP, Weyerhaeuser, Builders FirstSource, InSinkErator (WHR), Husky, HDX, Glacier Bay and Hampton Bay (HD store brands), Ames (Griffon), Johns Manville (BRK-B). "Ace" needs the 3a fix.
- **Home services.** Public, missing: Vivint (NRG), Nest (GOOGL), Ecolab, First American Home Warranty (FAF), Western Exterminator and Ehrlich (Rentokil aliases). Missing `no_stock`: ServiceMaster, Merry Maids, Stanley Steemer, Chem-Dry, Two Men and a Truck, College Hunks, 1-800-GOT-JUNK, Mr. Handyman, Mr. Electric, Mr. Appliance, Benjamin Franklin Plumbing, One Hour Heating & Air, Aptive, Davey Tree.
- **Buying a house.** Public, missing: ★ Quicken Loans (RKT alias), Coldwell Banker, Century 21 and Sotheby's Realty (*verify*: Compass's purchase of Anywhere; otherwise HOUS), eXp, RE/MAX, Douglas Elliman, Offerpad, Clayton Homes (BRK-B), Taylor Morrison, Century Communities, Tri Pointe, LGI, Stewart Title. Missing `no_stock`: Howard Hanna, Weichert, Long & Foster.

#### Money

- **Banks.** Public, missing: Goldman Sachs (Marcus, Apple Card), BMO, RBC, Scotiabank, Santander, Barclays (all in pool), Credit Karma (INTU), Cash App (XYZ), Venmo and PayPal (stretch), Dave, LendingClub, First Citizens. Missing `no_stock`: Fidelity, Vanguard, credit unions, PenFed.
- **Ways to pay.** ★ Fiserv/Clover. Public, missing: Shop Pay (SHOP), Amazon Pay, Synchrony (in pool), Green Dot, Bill.com, Jack Henry, Lightspeed, Paysafe. Missing `no_stock`: Wise, MoneyGram, Samsung Pay.
- **Wall Street.** Public, missing: ★ Citi, ★ Wells Fargo, Berkshire Hathaway, Brookfield (in pool), BNY, State Street, Northern Trust, T. Rowe Price, Franklin Templeton, Invesco, Carlyle, TPG, Ares, Blue Owl (in pool), Jefferies, Ameriprise, UBS, Deutsche Bank, Barclays, FactSet, Morningstar.
- **Insurance.** ★ The rule names health insurance, but only UnitedHealthcare counts. Add Humana, Cigna, Aetna (CVS), Anthem/Elevance, Centene, Molina and Oscar, all in pool. Also missing: Esurance and National General (ALL aliases), Mercury, Cincinnati Financial, Hanover, Assurant, Brighthouse, Jackson, Corebridge, Equitable, Primerica, Colonial Penn (CNO), Transamerica (Aegon), Healthy Paws (CB). Missing `no_stock`: The General, Safeco.
- **Crypto stocks.** Public, missing: Core Scientific, TeraWulf, Bitfarms, Bitdeer, Bit Digital, eToro, Figure, Exodus, SharpLink, BitMine, Twenty One, Trump Media (stretch), GameStop (stretch). Missing `no_stock`: Crypto.com, Kraken (*verify* IPO), Grayscale.
- **Things you pay for every month.** Public, missing: ★ Max and HBO (see 4.1), ★ Paramount+, Geico (BRK-B), Sam's Club and Walmart+ (WMT), DashPass (DASH), Uber One, Instacart+, Ring (AMZN), Dropbox, PlayStation Plus (SONY), YouTube TV and YouTube Premium (GOOGL alias, check), WeightWatchers, Sling (EchoStar). Missing `no_stock`: State Farm, ChatGPT, LA Fitness, Orangetheory, DirecTV, Nintendo Online, Patreon, HelloFresh, Canva.

#### Tech and media

- **Apps on your phone.** Public, missing: ★ Instacart, ★ Airbnb (both in pool), LinkedIn, Candy Crush, Teams and Outlook (MSFT), Google Maps and Waze (GOOGL), Apple Music (AAPL), Hulu and Disney+ (DIS), Temu (PDD), Zillow, Yelp, Grindr, Twitch, Expedia, Booking, Tripadvisor, Ticketmaster, Truth Social. Missing `no_stock`: ★ TikTok, X/Twitter, Discord (*verify*: IPO reported for 2026), ChatGPT, Shein, Telegram, Signal, Strava, Zelle, CapCut, Life360 (actually public: LIF).
- **Social media.** Public, missing: Nextdoor, Rumble, Bilibili, Zhihu, Life360 (stretch), Yelp (stretch). Missing `no_stock`: Tumblr, Quora, WeChat, Lemon8, CapCut, Clubhouse, Patreon, OnlyFans, Vimeo.
- **Streaming, TV & music.** ★ Max, HBO, Paramount+, CBS, CNN, TNT, MTV, Nickelodeon (see 4.1). Also missing: ABC (DIS), Roku, Pluto, Crunchyroll (SONY), Starz, Sling, Amazon Music (AMZN), Tidal (XYZ). Missing `no_stock`: DirecTV, Univision, SoundCloud, DAZN, PBS, NPR.
- **Movie studios & cinemas.** ★ Warner Bros. and Paramount are both missing (see 4.1). Also missing: MGM (alias), TriStar (SONY), Starz, Dolby, Fandango. Missing `no_stock`: A24 is listed, but Miramax, Angel Studios (*verify*) and Cineworld are not.
- **Famous characters.** Only 13 answers. ★ Pixar, Woody, Kermit, the Muppets and Family Guy (DIS). Curious George and Shrek (CMCSA). Barney, Polly Pocket, American Girl and Monster High (MAT). Power Rangers, Furby and the Monopoly man (HAS). Pink Panther (AMZN). Clifford (Scholastic). Wednesday (NFLX). Squishmallows (BRK-B). Plus every WBD and PSKY character in 4.1. Today this is the most frustrating category in the game (19 no-stock brands against 13 answers).
- **Music.** Public, missing: Shazam (AAPL), Lollapalooza, Bonnaroo and House of Blues (LYV), MTV, BET and CMT (PSKY), Cumulus, Townsquare. Missing `no_stock`: Capitol, Island, Motown, Geffen (UMG labels), JBL, Harman, Sennheiser, Roland, Steinway, Sweetwater, DistroKid.
- **News you read and watch.** ★ CNN (4.1), ★ CBS News (4.1), ★ USA Today (Gannett, renamed USA TODAY Co. in 2025, *verify*), MSNBC (MS NOW) and CNBC (*verify*: the Versant spin-off from Comcast), Newsmax (2025 IPO), Tegna (*verify*: being bought by Nexstar), BuzzFeed and HuffPost, Today and GMA (aliases). Missing `no_stock`: LA Times, Chicago Tribune, Boston Globe, Newsweek, Time, The Economist, FT, Yahoo News, Weather Channel.
- **Video games.** ★ Microsoft and Sony franchise aliases: Overwatch, Diablo, World of Warcraft, Fallout, Skyrim, Elder Scrolls, Doom, Bethesda, Gears of War, Forza and Mojang (MSFT). Spider-Man, Uncharted, Gran Turismo, Horizon and Bungie/Destiny (SONY). Civilization, XCOM, Mafia and WWE 2K (TTWO). Meta Quest and Oculus (META). Alienware (DELL). HyperX (HPQ). Turtle Beach. Twitch (AMZN). Missing `no_stock` aliases: Switch, Steam Deck, Riot/League of Legends, FIFA/EA Sports FC, Apex Legends, The Sims, Resident Evil, Street Fighter, Final Fantasy, Sonic, Pac-Man, Metal Gear, Razer, Asus, MSI. The EA take-private is already handled. This category is fragile: most famous makers have no US stock.
- **Gadgets.** Public, missing: Ring (AMZN), Beats (AAPL), Nokia, Roku, Philips, Oral-B and Braun (PG), BlackBerry, Tile (Life360), Vizio (WMT). Missing `no_stock`: Galaxy, Lenovo, Motorola, JBL, TCL, Hisense, Canon, Nikon, Fujifilm, Nintendo, Asus, Acer, Razer, Roomba (iRobot, bankrupt 2025).
- **Computers & printers.** Public, missing: iPad (AAPL), Lexmark (now Xerox's), Compaq (HPQ), Crucial (MU), Kensington (ACCO), Pure Storage, Netgear, Turtle Beach, HP Omen and Envy (aliases). Missing `no_stock`: Toshiba, Gateway, Kingston, Synology.
- **Chipmakers.** Public, missing: STMicro (not in pool), Coherent, Credo, Astera Labs and Ambarella (all in pool), Qorvo, Teradyne, Entegris, Amkor, UMC, ASE, Lumentum, Mobileye, Wolfspeed, Cirrus Logic, Rambus. Missing `no_stock`: Samsung, Infineon, Renesas, MediaTek.
- **Things powering AI.** Missing: Apple, Tesla, Qualcomm, Cisco, HPE, ServiceNow, Equinix and Digital Realty, Applied Materials, Lam and KLA (all in pool). Missing `no_stock` aliases: Claude, Grok, Perplexity, Mistral, Databricks, Scale AI, Midjourney, DeepSeek, Samsung, SK Hynix.
- **Software at work.** Public, missing: Webex (CSCO), Autodesk/AutoCAD, RingCentral, 8x8 (in pool), SAP Concur, Bill.com, Expensify, Procore, Workiva, Sprout Social. Missing `no_stock`: Smartsheet and Zendesk (private), Calendly, Lucid, Gusto (listed), Qualtrics, SurveyMonkey.
- **Cybersecurity.** Public, missing: Cisco (Splunk, Duo), IBM, Broadcom (Symantec), OpenText (Webroot, Carbonite), Commvault, Telos, Radware, N-able, CLEAR. Missing `no_stock`: NordVPN, ExpressVPN, Malwarebytes, Bitdefender, Sophos, Darktrace, Proton, Bitwarden, Dashlane.
- **The internet's plumbing.** Public, missing: F5, Juniper/HPE, Corning (fiber), Nokia and Ericsson, Cogent, Rackspace, Heroku (CRM), Linode (AKAM), GitHub (MSFT), VMware (AVGO), Pure Storage, NetApp, Vertiv, Dynatrace, PagerDuty. Missing `no_stock`: Starlink.
- **Advertising.** Public, missing: Roku, Microsoft Advertising/Bing, Walmart Connect, Instacart Ads, DoubleVerify, Zeta, Viant, Digital Turbine, Comscore, Cardlytics, Accenture Song/Droga5, and agency aliases (Ogilvy, GroupM and VML to WPP; BBDO, DDB, TBWA, McCann and FCB to OMC). Clear Channel Outdoor needs a check (*verify* buyout).
- **Phone & internet providers.** ★ Optimum (Altice), Boost Mobile, HughesNet and Dish (EchoStar), Verizon Fios and Xfinity Mobile (3b). Also missing: Frontier (*verify*: Verizon deal), Google Fiber and Google Fi (GOOGL), Rogers (in pool), US Cellular (TDS/TMUS), Fido, Koodo and Virgin Plus (Canadian aliases). Missing `no_stock`: Starlink, DirecTV, Consumer Cellular, Astound.

#### Getting around and travel

- **Airlines, cruises & hotels.** `no_stock` is empty. Public, missing: Choice Hotels (CHH, in pool), Viking (VIK, in pool), Copa and LATAM (in pool), Holiday Inn (IHG), Hampton Inn and Waldorf (HLT aliases), Ritz-Carlton, Sheraton and Westin (MAR aliases), Disney Cruise (DIS), Hawaiian (ALK alias), Sun Country, Ryanair. Missing `no_stock`: Spirit (bankrupt), Best Western, Motel 6, Four Seasons, Air Canada.
- **Car brands.** Public, missing: BRP (Can-Am, Sea-Doo, Ski-Doo), Peterbilt and Kenworth (PCAR), Hummer and Cadillac (GM aliases, check). Missing `no_stock`: VW and Mercedes short forms (3a), Infiniti, Genesis, Mini, Land Rover, Jaguar, Aston Martin, Yamaha, Kawasaki, Suzuki, Ducati, Triumph, KTM, Freightliner, Mack.
- **Buying & fixing cars.** Public, missing: Edmunds (KMX), Pep Boys (Icahn), LKQ, Dorman, America's Car-Mart. Missing `no_stock`: Autotrader, Caliber Collision, Gerber Collision, Mister Car Wash (*verify*), Manheim.
- **Road trip stops.** Public, missing: Wendy's, IHOP, Dairy Queen, Holiday Inn, Advance Auto, NAPA, Goodyear, Jiffy Lube, Tesla Superchargers, ChargePoint, EVgo, TA and Thorntons (BP), Costco gas, Walmart. Missing `no_stock`: Speedway, Kwik Trip, RaceTrac, Citgo, Subway, Chick-fil-A, Waffle House, Best Western, Motel 6, Enterprise, AAA.
- **Shipping & delivery.** Public, missing: ★ BNSF (BRK-B), Expeditors, Schneider, Werner, Hub Group, ArcBest, Pitney Bowes, Roadie (UPS).
- **Things that fly.** Public, missing: Embraer, Honeywell, Sikorsky (LMT alias), Spirit AeroSystems (BA alias), Beta Technologies, Eve, Vertical, Kratos, Red Cat.
- **Space.** ★ SpaceX and Starlink aren't in `no_stock` (*verify* first: reported IPO plans for 2026). Public, missing: L3Harris, RTX, EchoStar, Amazon Kuiper (AMZN), Spire. Missing `no_stock`: NASA, ULA.
- **Defense & military.** Public, missing: Honeywell, GE Aerospace, Leonardo DRS, Elbit, Parsons, KBR, Teledyne, Olin (Winchester), Oshkosh, Sikorsky (LMT), Rocket Lab.

#### Health and personal care

- **Health care.** Kaiser, Blue Cross and BCBS need the 3a fix. Public, missing: Fresenius (dialysis), GoodRx, Hinge Health, Omada, Talkspace, Concentra, Brookdale. Missing `no_stock`: Walgreens.
- **Drugs in TV ads.** Mostly good. Missing: Cialis (LLY), Nurtec and Chantix (PFE), Nucala (GSK), Calquence and Enhertu (AZN). Missing `no_stock`: Genentech, Boehringer (alias).
- **In the medicine cabinet.** Public, missing: Prestige Consumer Healthcare (Clear Eyes, Dramamine, Monistat, Chloraseptic, Luden's, BC/Goody's; not in pool), Olly and Vaseline (UL), Emergen-C, Benefiber and Nicorette (HLN), Metamucil (PG), Zicam (CHD), Ensure (ABT), Systane (ALC), Refresh (ABBV). Missing `no_stock`: Allegra, Dulcolax, Unisom (Opella), Miralax, Midol, Flintstones (Bayer), Delsym, Airborne (Reckitt), Aquaphor.
- **Makeup, skincare & hair.** Public, missing: Olaplex, Remington (SPB), Philips Norelco, Braun (PG), Dr. Squatch, TRESemmé, St. Ives and Shea Moisture (UL), Native (PG), Bumble and bumble and MAC (EL aliases). Missing `no_stock` aliases: NYX, Urban Decay, Kiehl's, La Roche-Posay, IT Cosmetics (L'Oréal), Nivea, Eucerin (Beiersdorf), Jergens, Bioré (Kao), NARS, Benefit, Cetaphil, Skims, Dyson, Sol de Janeiro.
- **Eyes & teeth.** Public, missing: Aquafresh and Biotène (HLN), Tom's of Maine and Hello (CL), Scope and Glide (PG), Envista (Spark aligners), Solventum (3M Oral Care), Target Optical, Biofinity (COO), Air Optix (ALC). Missing `no_stock`: Luxottica (3a), Zenni, 1-800 Contacts, VSP, EyeMed, Aspen Dental, SmileDirectClub.
- **Medical devices.** Public, missing: Masimo, Smith & Nephew, Cooper, Embecta, Beta Bionics, Butterfly, Owlet, Glaukos, plus product aliases: Mako (SYK), Ion (ISRG), Watchman (BSX), MitraClip and Lingo (ABT), Stelo and G7 (DXCM), t:slim (TNDM), MiniMed (MDT), Impella (JNJ). Hologic needs a check (*verify*: taken private in 2026?).
- **Diet & wellness.** Public, missing: ★ BetterHelp (TDOC), Talkspace, Beachbody, Clif (MDLZ), Larabar and Fiber One (GIS), Muscle Milk (PEP), Fairlife and Core Power (KO), Olly (UL), Metamucil (PG), Zicam (CHD), Healthy Choice (CAG). Missing `no_stock`: Jenny Craig, Nutrisystem, SlimFast, Calm, Headspace.
- **Gyms & fitness.** Public, missing: ★ Gatorade (PEP), BodyArmor (KO), Ghost (KDP), Alani Nu (CELH), Athleta (GAP), Precor (PTON), Hoka, On and Brooks, Callaway/Topgolf, WeightWatchers. Missing `no_stock`: LA Fitness, Crunch, YMCA, F45, SoulCycle, Barry's, Gymshark, Alo, Vuori, Optimum Nutrition.
- **Pets.** Public, missing: 9Lives, Rachael Ray Nutrish and Kibbles 'n Bits (POST, since the 2023 Smucker deal), Healthy Paws (CB), Lemonade Pet (LMND), BarkBox, Spectrum Brands (Tetra, Nature's Miracle). Check whether Milk-Bone and Meow Mix stayed with Smucker. Missing `no_stock`: Mars (Iams, Greenies, Temptations, Whiskas, Sheba, Cesar, Nutro), Nestlé Purina (Friskies, Fancy Feast, Beneful, Tidy Cats), Heartgard, NexGard, Frontline (Boehringer), Kong, The Farmer's Dog.

#### Fun and sports

- **Pro sports.** Public, missing: ★ Knicks and Rangers (MSGS, not in pool), Caesars, BetMGM, Penn/ESPN Bet and BetRivers (in pool), Vivid Seats, TNT, CBS, YouTube TV (GOOGL), Apple TV (AAPL), Blue Jays, Raptors and Maple Leafs (RCI), Topgolf. Missing `no_stock`: Yankees and Packers (3a), Lakers, Celtics, Warriors, WNBA.
- **Vegas & betting.** Public, missing: Planet Hollywood, Paris, Flamingo, LINQ, Cromwell and Harrah's (CZR aliases), Cosmopolitan and Borgata (MGM), Orleans, Gold Coast, Sam's Town and Suncoast (BYD), Durango (RRR), Brightstar Lottery (the former IGT), Light & Wonder (*verify* US listing). Missing `no_stock`: Treasure Island, Circus Circus, Palms, PrizePicks, Underdog, Kalshi, Polymarket.
- **A day out.** Public, missing: ★ park names. Epcot, Magic Kingdom, Animal Kingdom and Hollywood Studios (DIS). Islands of Adventure, Epic Universe and Volcano Bay (CMCSA). Kings Island, Knott's, Kings Dominion, Carowinds and Cedar Fair (FUN). Also Topgolf, Fandango, House of Blues (LYV). Missing `no_stock`: Hersheypark (owned by the Hershey Trust, not HSY), Dollywood, Silver Dollar City, Kalahari, Meow Wolf.
- **Sin stocks.** Public, missing: Boyd, Red Rock, Monarch, Rush Street, Accel (all in pool), Light & Wonder, Brightstar, MGP Ingredients, Willamette Valley (in pool), Organigram, Village Farms, High Tide, RCI Hospitality, NJOY, Zyn and IQOS aliases. "Flutter" alone doesn't match (3b). Optional stretch: Smith & Wesson, Ruger.
- **Brands at the ballpark.** Public, missing: Nathan's (not in pool), Dippin' Dots (JJSF alias), Under Armour, David sunflower seeds (CAG). Missing `no_stock`: Yankee Stadium, Dodger Stadium, Fenway, Topps, Rawlings, Big League Chew. Comerica Park needs a check (*verify*: Comerica bought by Fifth Third).
- **Toys & kids' stuff.** Public, missing: ★ Hasbro game names (Candy Land, Connect 4, Battleship, Operation, Sorry!, The Game of Life, Trouble, Scrabble, Magic: The Gathering, Easy-Bake), Mattel's Little People and Monster High, Similac (ABT), Honest Company, Children's Place. Missing `no_stock`: VTech, LeapFrog, Playmobil, Ty, Radio Flyer, Chicco, Graco is listed, Gerber, Cocomelon, Rubik's.

#### Other

- **Brands that became words.** Public, missing: Band-Aid (KMB, *verify* Kenvue deal closed), Crock-Pot (NWL), Styrofoam (DOW), Popsicle (MICC), Coke (KO), Bubble Wrap (Sealed Air, *verify* take-private). Missing `no_stock`: Tupperware, ChapStick, Dumpster, Rollerblade, Thermos, Windex, Jacuzzi (listed), Zamboni.
- **Famous mascots.** Aliases: "Geico gecko", "Duolingo owl", "Cap'n/Captain Crunch" (PEP), "the King" (QSR), Mrs. Butterworth (CAG). Public, missing: Coca-Cola polar bears (KO), Taco Bell chihuahua (YUM), Honey Nut Cheerios bee, Trix rabbit and Lucky (check GIS aliases), the Monopoly man (HAS). Missing `no_stock`: Jake from State Farm, the Liberty Mutual emu, Chick-fil-A cows, Charlie the Tuna, Snuggle bear, Mr. Mucus.
- **Named after a real person.** Public, missing: ★ Kohl's, Dillard's, Estée Lauder, Morgan Stanley, Jack Daniel's, Coors, Smucker's (all in pool), Merrill (BAC), Abbott, Merck, Anheuser-Busch, Sam Adams, Duncan Hines, Marie Callender's, Orville Redenbacher, Dave & Buster's, Kraft, Hormel, Procter & Gamble, Colgate, Sherwin-Williams, Black & Decker, Otis, Dow, DuPont, Lockheed, Northrop, Bristol Myers, Cadillac, Lincoln. Missing `no_stock`: Kellogg's, Walgreens, Nordstrom, Porsche, Mercedes, Lamborghini, Wrigley, Mars, Nestlé, Gucci, Prada, Chanel, Dior, Louis Vuitton, Adidas.
- **Founded before 1900.** Public, missing: ★ Goldman Sachs (1869), ExxonMobil (Standard Oil, 1870), Chevron (1879), Nokia (1865), Philips (1891), Ericsson (1876), Fiat (1899), Peugeot (1810), BNY (1784), State Street (1792), Northern Trust (1889), Aetna (1853), Chubb (1882), John Hancock (1862), Berkshire Hathaway (1839), Unilever (Lever Bros., 1885), Jell-O (1897), Cracker Jack (1896), Tootsie Roll (1896), Cadbury (1824), Oscar Mayer (1883), Armour (1867), Dole (1851), Quaker (1877), Pillsbury (1872), Post (1895), Cream of Wheat (1893), Schweppes (1783), Vernors (1866), Poland Spring (1845), Lea & Perrins (1837), Grey Poupon (1866), Baker's Chocolate (1764), Breyers (1866), Listerine (1879), Johnnie Walker (1820). Missing `no_stock`: Nestlé, Bayer, Heineken, Bacardi, Jameson, Sears, Hermès, Cartier, Louis Vuitton.
- **Named after a place.** Public, missing: Budweiser (the city of Budweis), Marlboro (a London street; MO), Winston and Salem (Winston-Salem; BTI), Fig Newtons (Newton, MA; MDLZ), Old Bay (MKC), Poland Spring and Zephyrhills (PRMB), Pacifico (STZ), Royal Caribbean, Norwegian, Holland America, HSBC, TSMC, PG&E, Southern California Edison, Georgia Power, Florida Power & Light, Hawaiian Electric, Malibu Boats, Grand Canyon Education, Hollywood Casino (PENN), Bank of Montreal, Bank of Nova Scotia, Canadian National and Canadian Pacific, Canadian Solar, PNC (Pittsburgh), NYSE (ICE), CME (Chicago). **Consistency decision needed:** American Airlines and American Express count, but American Eagle, American Water and American Electric Power don't. Decide whether "American", "Canadian" and "First" count, then apply it everywhere.
- **Animals in the logo.** Public, missing: TripAdvisor (owl), Mailchimp (INTU), NBC peacock (CMCSA), El Pollo Loco (chicken), Budweiser (eagle), Blue Owl, T. Rowe Price (bighorn sheep), Barclays (eagle), ING (lion), Lloyds (horse), RBC (lion), Playboy, HF Sinclair (the Sinclair dinosaur), Goldfish (CPB), Klondike (polar bear; MICC), Alfa Romeo and Abarth (STLA), Arctic Cat (TXT). Missing `no_stock`: Twitter/X, Nestlé (nest), Panda Express, Hooters, Red Lobster, Greyhound, Jägermeister, Wild Turkey, Grey Goose, Jose Cuervo, Caribou Coffee.
- **A color in the name.** Public, missing: Old Navy (GAP), Blue Nile (SIG), Blue Jays (RCI), Silverado (GM), Silversea (RCL), Black Hills, Blackbaud, Black Rock Coffee, Gold Fields (in pool), Gold Peak (KO), Gold Medal and Golden Grahams (GIS), Pink (VSCO), Ivory (PG), Green Giant (BGS), Golden Entertainment. Stretch: Reddit, Cardinal Health.
- **A number in the name.** Public, missing: L3Harris, C3.ai, 76 (PSX alias), Five Star notebooks (ACCO; "five star" doesn't match at the moment), 2K (TTWO), Coke Zero (KO), OneMain, Regent Seven Seas (NCLH), Century 21. **Decide** whether "First ___" counts. Fifth Third counts and First Solar is a stretch, but First Citizens, FirstEnergy and First Horizon don't.
- **Back to school.** ★ Five Star doesn't match (see above). Public, missing: Nike, Converse, Under Armour, Vans (stores and shoes are in the rule), Oreo and Chips Ahoy (MDLZ), Lay's and Doritos (PEP), Gushers and Fruit Roll-Ups (GIS), Mott's (KDP), Prismacolor, Contigo (NWL), Hydro Flask (HELE), Glad (CLX), Pottery Barn Kids, Amazon, Kohl's, Dollar Tree, Dollar General, Lands' End, Children's Place, McGraw Hill (2025 IPO), Wiley, Kaplan (GHC), Nerdy/Varsity Tutors, Barnes & Noble Education. Missing `no_stock`: Pilot, Pentel, Zebra pens (not ZBRA), Avery, Fjällräven, Office Depot (*verify*), Cengage, PowerSchool.
- **Getting hired.** Public, missing: Kforce, ASGN, Insperity, TriNet, AMN Healthcare, Barrett, Sterling (FA), SAP SuccessFactors, Oracle Taleo, Care.com (IAC). Missing `no_stock`: Greenhouse, Lever, Toptal, TaskRabbit, Thumbtack, Snagajob. Monster needs the 3a fix.
- **Side hustles.** Public, missing: ★ YouTube (GOOGL), ★ Instagram and Facebook Marketplace (META), Twitch, Amazon KDP, Amazon Seller and Mechanical Turk (AMZN), Ibotta, Honey (PYPL), Roadie (UPS), Postmates (UBER), Care.com (IAC), Nerdy, Udemy, Shutterstock and Getty, Booking.com. Missing `no_stock`: TikTok, Mercari, Depop (*verify*), OfferUp, Whatnot, StockX, Craigslist, Patreon, OnlyFans, Substack.
- **Made in a lab.** Public, missing: ★ Kevlar, nylon and Mylar (DD aliases), Gatorade (University of Florida lab; PEP), Pampers, Swiffer and Crest (PG), Pyrex and CorningWare (GLW), Avery labels, Nalgene (Thermo Fisher), Listerine and Band-Aid (KMB), Bubble Wrap (Sealed Air, *verify*), Viagra and Botox (stretch). Missing `no_stock`: Tupperware.
- **On the farm.** Public, missing: Valmont, Elanco, Dole, Fresh Del Monte, Mission Produce, Pilgrim's, Smithfield, Hormel, Ingredion, Darling, ICL, Intrepid Potash, Trimble, Titan Machinery. Missing `no_stock`: Monsanto (Bayer).
- **Big machines.** Public, missing: Fendt and Massey Ferguson (AGCO), Pierce (OSK), Potain (MTW), Trinity, Toro and Ditch Witch, Elgin and Vactor (FSS), GE Transportation (WAB). Missing `no_stock`: Freightliner, Western Star, International, Navistar.
- **Gold, copper & steel.** Public, missing: AngloGold Ashanti, Royal Gold, Sibanye-Stillwater, Harmony, Alamos, B2Gold, Equinox, IAMGOLD, Eldorado, Hudbay, Gerdau and CSN (in pool), Ternium, POSCO, Kaiser Aluminum, Constellium, Carpenter, Reliance, USA Rare Earth. Missing `no_stock`: U.S. Steel (owned by Nippon Steel since 2025).
- **Oil & gas.** Public, missing: Cheniere, Hess (CVX alias), Pioneer (XOM alias), Expand/Chesapeake, Coterra, ONEOK, Suncor, Canadian Natural, Cenovus, Imperial/Esso, Eni (in pool), HF Sinclair, Transocean.
- **Solar, wind & batteries.** "Nextracker" doesn't match (needs an alias). Public, missing: AES, Ormat, Clearway, Eos, Generac, Ballard.
- **Nuclear & uranium.** Public, missing: Westinghouse (CCJ alias), Lightbridge, Mirion, enCore, Ur-Energy, Uranium Royalty, NextEra (stretch). Missing `no_stock`: TVA (listed), Holtec.
- **The power company.** Public, missing: ★ National Grid (not in pool), PacifiCorp, NV Energy and MidAmerican (BRK-B), OG&E, Portland General, IDACORP, Alliant, Avista, Black Hills, NorthWestern, Spire, Southwest Gas, ONE Gas, UGI, plus subsidiary aliases (Oncor to SRE; TXU to VST; Ohio Edison and JCP&L to FE; KCP&L and Westar to EVRG; Piedmont to DUK).
- **Landlords.** Public, missing: Empire State Realty, Blackstone, AvalonBay, Equity Residential, SBA, Kimco, Host Hotels, Weyerhaeuser, Sun Communities, Healthpeak, Americold, W. P. Carey, Camden, Essex.
- **Big in China.** Public, missing: iQIYI, Miniso, Futu, Tiger Brokers, Pony.ai, WeRide, Hesai, Chagee, Zhihu, Full Truck Alliance, Kanzhun, Atour, GDS, Kingsoft Cloud. Missing `no_stock`: Pop Mart, Mixue, Haidilao, Anta, Geely, Zeekr. Luckin needs the 3a fix.
- **Made in Canada.** Public, missing: ★ Barrick, Kinross, Pan American, NexGen and Denison (all in pool), ★ Molson Coors, BRP, Fortis, Algonquin, TransAlta, Pembina, CAE, Imperial Oil/Esso, CGI, Descartes, Lightspeed, B2Gold, Hudbay, Arc'teryx (stretch). Aliases: CNRL, Esso, PotashCorp, RBI.
- **Made in Europe.** ★ GlaxoSmithKline doesn't match (alias). Public, missing: Linde (in pool), CRH, NXP, STMicro, Alcon, Flutter (Irish), Klarna (Swedish), Ryanair, IHG, National Grid, ArcelorMittal and Rio Tinto (in pool), Telefónica, BBVA, Lloyds, Polestar, argenx, Ferrovial. Missing `no_stock`: Kering, Hermès, Chanel, Burberry, Prada, Moncler, Richemont, Rolex, Swatch, Danone, Reckitt, Henkel, Carlsberg, Pernod Ricard, Inditex, Tesco, Allianz, AXA, Rolls-Royce, BAE, Vestas, Ørsted, Maersk.
- **Big in Latin America.** Public, missing: Embraer, Southern Copper (in pool), Credicorp, Buenaventura, Banco de Chile, Enel Chile, TIM Brasil, Telefônica Brasil (Vivo), Inter&Co, VTEX, Volaris, Grupo Aval, Ternium, Tenaris, Vista, Pampa, Banco Macro, Telecom Argentina, Adecoagro. Aliases: Guaraná and Quilmes (ABEV), Inca Kola (KO).

### 4.4 Possibly wrong or doubtful entries

Few outright errors turned up. The existing answers are accurate. Things to check:

- **Milk-Bone (Smucker's).** Post Holdings bought several Smucker pet brands in 2023. Confirm Milk-Bone stayed with Smucker.
- **Kimberly-Clark for Kenvue brands** (Tylenol, Neutrogena, Listerine, Band-Aid). This is right only if the KMB–Kenvue deal has closed. It also means a 2023 or 2024 guess of "Tylenol" earns Kimberly-Clark's return for that year, not Kenvue's. The same applies to every acquired brand mapped to its new owner (Discover to COF, Hostess to SJM). It's a known trade-off, but worth a line in the README.
- **"Vertex" in Went public in the 2020s** maps to Vertex Inc. (VERX, 2020 IPO). A player who means Vertex Pharmaceuticals (public since 1991) gets credit by accident. Consider removing the bare alias.
- **AAR in Things that fly.** AAR repairs aircraft and doesn't build them. Mark it as a stretch.
- **Las Vegas Sands in Vegas & betting.** It has owned nothing in Las Vegas since selling the Venetian in 2022. It's technically fine as "a casino company", but players typing "Venetian" are correctly told no-stock.
- **SanDisk in Went public in the 2020s.** It was public until 2016, so mark it as a stretch like Arm.

## 5. "Verify" list (2025–26 deals I couldn't confirm)

These change which ticker, if any, a brand belongs to. Check each before acting on the related lines above: Warner Bros. Discovery sale or split, Kimberly-Clark and Kenvue, Comcast's Versant spin-off (MSNBC, CNBC), Gannett's rename to USA TODAY Co., Nexstar and Tegna, Verizon and Frontier, Compass and Anywhere, Fifth Third and Comerica, Hologic going private, Sealed Air going private, Skyworks and Qorvo, Office Depot going private, Denny's going private, Light & Wonder's US listing, eBay and Depop, Discord, Kraken and SpaceX IPOs, Mister Car Wash, Guess and Hanes buyouts.

## 6. Difficulty: is every category guessable?

**What a typical player can do.** Most themed categories pass: an average person can name at least 2 or 3 answers in 30 seconds. Too niche for an average player:

| Tier | Categories |
| --- | --- |
| **Niche** (most players get 0–1) | Landlords, Advertising, The internet's plumbing, Nuclear & uranium, Big in Latin America, Getting hired, Big machines, Gold, copper & steel, Made in a lab, Medical devices, Shipping & delivery, Cybersecurity, Crypto stocks, Defense & military, Big in China, Solar, wind & batteries, Wall Street |
| **Ticker knowledge** (rule asks for the company, but you have to know tickers) | Tickers that spell words, One-letter tickers |

That's 19 categories. In the current schedule, **71 days a year have 2 or more of them, and 13 days have 3 or 4.** For example, 2027-01-22 is Big machines, Tickers that spell words and Gold, copper & steel; 2027-02-25 is Gold, copper & steel, Made in a lab and One-letter tickers.

**The no-stock wall.** These categories have about as many famous private or foreign brands as answers, so the obvious guesses fail:

| Category | No-stock brands | Answers |
| --- | --- | --- |
| Famous characters | 19 | 13 |
| Video games | 18 | 15 |
| Luxury & jewelry | 19 | 16 |
| Pizza night | 16 | 14 |
| Makeup, skincare & hair | 18 | 16 |
| News you read and watch | 11 | 11 |
| In your kitchen | 15 | 15 |
| Grocery stores | 16 | 16 |
| Car brands | 17 | 18 |
| Meat, milk & eggs | 15 | 16 |

The fixes in 4.1 and 4.3 move Characters, News, Movies and Streaming out of this list.

**Recommendations:**

1. Add a `hard: true` flag to the 19 niche categories, and have `dailySet()` pick at most one per day. It's a small change in the draw loop, but like `GAP` it reshuffles the schedule. Alternatively, keep them out of the daily 5 and offer them in a "hard mode".
2. Do the same for the food group (section 2), so the same nine food companies don't answer two rounds on one day.
3. Rewrite or retire anything that stays below about 15 playable answers after this audit (Sauces & spices, News, Famous characters, Movies, Toys), or widen its rule.
4. Easiest wins for the average player: fix Restaurant chains, Retail stores, Things to drink, Snacks, Apps and Super Bowl Sunday first. They come up most for casual players and today have the most top-5 misses.

## How to reproduce

The probe harness and schedule simulation were throwaway scripts that load the real functions from `src/index.html` and the built `data/prompts.json`:

- **Schedule.** Extract `hash`, `rng`, `EPOCH`/`GAP`, `dayNum`, `dayStr` and `dailySet` from `src/index.html`, set `RAW = DATA.prompts`, and call `dailySet(day)` for each day.
- **Matching.** Extract `norm`, `keys`, `lev` and `match`, set `KEYS` and `NOSTOCK` for one category, and call `match(guess)`.
- **2020s listings.** Use pool items whose first trading day (`item[5]`) is after 2020-01-10 and that aren't in `ipo-2020s`.
- **Word tickers.** Use pool tickers of 3 or more letters that appear in `/usr/share/dict/words` and aren't in `word-tickers`. Then filter by hand, because the dictionary includes proper nouns.
