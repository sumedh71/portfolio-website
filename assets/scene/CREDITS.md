# Campsite scene assets

Textures and HDR: Poly Haven (https://polyhaven.com), CC0 (public domain), 1k maps re-encoded to WebP. Real artwork in `covers/` is listed separately below.

| File | Poly Haven asset |
|---|---|
| `evening_field_1k.hdr` | HDRI "Evening Field" (environment lighting and reflections only; the sky is drawn by the scene) |
| `ground_*.webp` | Texture "Forest Ground 04" |
| `wood_*.webp` | Texture "Fine Grained Wood" |
| `fabric_*.webp` | Texture "Rough Linen" |
| `rock_*.webp` | Texture "Rock Boulder Dry" |
| `bark_*.webp` | Texture "Pine Bark" |

`*_diff` = colour (sRGB), `*_nor` = normal (OpenGL), `*_arm` = ambient occlusion (R), roughness (G), metalness (B).
`*_rough` = roughness only; no longer loaded, replaced by `*_arm`.

## Real artwork (`covers/`)

Album covers, film posters and book covers, used as the real artwork of the items in the scene. They are not CC0:
each belongs to its rights holder (label, studio or publisher) and is shown here only to depict the item. WebP, sRGB.
The Wikipedia posters are the low-resolution copies Wikipedia hosts for non-free images (about 220-250 px wide),
enlarged to 512 x 768. No real spine photos could be found for the books, so their spines and page edges are plain
(the spine in the cover's main colour, the pages off-white) with no invented text.

| File | Item | Source |
|---|---|---|
| `covers/album_alfredo.webp` | Alfredo, Freddie Gibbs & The Alchemist (album cover) | iTunes Search API: https://is1-ssl.mzstatic.com/image/thumb/Music124/v4/11/f5/72/11f572ef-f422-92b5-1a7e-b6cd882ddf85/194690217357_cover.jpg/512x512bb.jpg (store page https://music.apple.com/us/album/alfredo/1513978902) |
| `covers/album_bbb.webp` | beerbongs & bentleys, Post Malone (album cover) | iTunes Search API: https://is1-ssl.mzstatic.com/image/thumb/Music124/v4/55/9f/fb/559ffb75-3c00-abd6-7b1f-8b6b1518b173/18UMGIM22101.rgb.jpg/512x512bb.jpg (store page https://music.apple.com/us/album/beerbongs-bentleys/1373504837) |
| `covers/album_boniver.webp` | Bon Iver, Bon Iver, Bon Iver (album cover) | iTunes Search API: https://is1-ssl.mzstatic.com/image/thumb/Music124/v4/ac/f9/a6/acf9a654-55d3-29b8-cac0-fef50ac5a5be/mzi.gshakpry.jpg/512x512bb.jpg (store page https://music.apple.com/us/album/bon-iver-bon-iver/438685974) |
| `covers/album_quietheavydreams.webp` | Quiet, Heavy Dreams, Zach Bryan (album cover) | iTunes Search API: https://is1-ssl.mzstatic.com/image/thumb/Music125/v4/46/d1/f7/46d1f7fb-975b-0bdc-e831-eb28242ba3cf/093624884262.jpg/600x600bb.jpg (store page https://music.apple.com/us/album/quiet-heavy-dreams-ep/1541426415) |
| `covers/album_mechanicalbull.webp` | Mechanical Bull, Kings of Leon (album cover) | iTunes Search API: https://is1-ssl.mzstatic.com/image/thumb/Music115/v4/07/ae/f4/07aef449-241e-fca0-028f-cc71fe65db52/886444064361.jpg/600x600bb.jpg (store page https://music.apple.com/us/album/mechanical-bull-expanded-edition/1435640185) |
| `covers/album_haveaniceday.webp` | Have a Nice Day, Treaty Oak Revival (album cover) | iTunes Search API: https://is1-ssl.mzstatic.com/image/thumb/Music116/v4/f2/fb/d9/f2fbd9f0-1e34-404d-8f40-ddde0038e13a/artwork.jpg/600x600bb.jpg (store page https://music.apple.com/us/album/have-a-nice-day/1715442451) |
| `covers/poster_nocountry.webp` | No Country for Old Men (2007), theatrical poster | Wikipedia (https://en.wikipedia.org/wiki/No_Country_for_Old_Men), file https://en.wikipedia.org/wiki/File:No_Country_for_Old_Men_poster.jpg: https://upload.wikimedia.org/wikipedia/en/8/8b/No_Country_for_Old_Men_poster.jpg?utm_source=en.wikipedia.org&utm_campaign=imageinfo&utm_content=thumbnail_unscaled |
| `covers/poster_twbb.webp` | There Will Be Blood (2007), theatrical poster | Wikipedia (https://en.wikipedia.org/wiki/There_Will_Be_Blood), file https://en.wikipedia.org/wiki/File:There_Will_Be_Blood_Poster.jpg: https://upload.wikimedia.org/wikipedia/en/d/da/There_Will_Be_Blood_Poster.jpg?utm_source=en.wikipedia.org&utm_campaign=imageinfo&utm_content=thumbnail_unscaled |
| `covers/poster_django.webp` | Django Unchained (2012), theatrical poster | Wikipedia (https://en.wikipedia.org/wiki/Django_Unchained), file https://en.wikipedia.org/wiki/File:Django_Unchained_Poster.jpg: https://upload.wikimedia.org/wikipedia/en/8/8b/Django_Unchained_Poster.jpg?utm_source=en.wikipedia.org&utm_campaign=imageinfo&utm_content=thumbnail_unscaled |
| `covers/book_ddia.webp` | Designing Data-Intensive Applications, Martin Kleppmann (O'Reilly 2017, ISBN 9781449373320), front cover | Open Library Covers API: https://covers.openlibrary.org/b/id/8434671-L.jpg |
| `covers/book_agents.webp` | Building Applications with AI Agents, Michael Albada (O'Reilly 2025, ISBN 9781098176501), front cover | O'Reilly cover image: https://learning.oreilly.com/library/cover/9781098176495/600w/ |
| `covers/book_meridian.webp` | Blood Meridian, Cormac McCarthy (Vintage International, ISBN 9780679728757), front cover | Target product image (current printing): https://target.scene7.com/is/image/Target/GUEST_c4250ef2-2509-437e-ad90-b68e71582f73?wid=800&hei=1200&fmt=png |
| `covers/book_bell.webp` | For Whom the Bell Tolls, Ernest Hemingway (Scribner, ISBN 9780684803357), front cover | Amazon product image (current printing; back cover confirms the ISBN): https://m.media-amazon.com/images/I/71Vrxr9o8jL._SL1500_.jpg |
| `covers/book_eden.webp` | East of Eden, John Steinbeck (Penguin, ISBN 9780142004234), front cover | Open Library Covers API: https://covers.openlibrary.org/b/id/9255321-L.jpg |
| `covers/watch_barrylyndon.webp` | Barry Lyndon (1975), US one-sheet (awards style) | Posteritati https://posteritati.com/poster/2518/barry-lyndon-1975-us-one-sheet-poster : https://cdn.posteritati.com/posters/000/000/075/950/barry-lyndon-lg-web.jpg |
| `covers/watch_mulholland.webp` | Mulholland Drive (2001), US one-sheet (Watts style) | Posteritati https://posteritati.com/poster/19502/mulholland-drive-2001-us-one-sheet-poster : https://cdn.posteritati.com/posters/000/000/075/739/mulholland-drive-lg-web.jpg |
| `covers/watch_millers.webp` | Miller's Crossing (1990), theatrical poster | IMP Awards: http://www.impawards.com/1990/posters/millers_crossing.jpg |
| `covers/watch_fargo.webp` | Fargo, TV series (FX, 2014), season 1 poster | IMP Awards: http://www.impawards.com/tv/posters/fargo_xlg.jpg |
| `covers/read_clockwork.webp` | A Clockwork Orange, Anthony Burgess (Penguin Modern Classics, ISBN 9780141182605), front cover | Open Library Covers API: https://covers.openlibrary.org/b/isbn/9780141182605-L.jpg |
| `covers/read_451.webp` | Fahrenheit 451, Ray Bradbury (Simon & Schuster, 60th anniversary cover), front cover | iTunes Search API: https://is1-ssl.mzstatic.com/image/thumb/Publication123/v4/93/e0/2b/93e02bc2-3438-5d55-a588-d20d16054489/9781439142677.jpg/800x1200bb.jpg (store page https://books.apple.com/us/book/fahrenheit-451/id459394388) |
| `covers/read_kingsmen.webp` | All the King's Men, Robert Penn Warren (ISBN 9780547536842), front cover | iTunes Search API: https://is1-ssl.mzstatic.com/image/thumb/Publication126/v4/8a/c6/d3/8ac6d3ea-7416-2194-c48c-47934144e7e7/9780547536842.jpg/800x1200bb.jpg (store page https://books.apple.com/us/book/all-the-kings-men/id1602731294) |
| `covers/read_montecristo.webp` | The Count of Monte Cristo, Alexandre Dumas (Penguin Classics, ISBN 9780141901251), front cover | iTunes Search API: https://is1-ssl.mzstatic.com/image/thumb/Publication112/v4/94/5d/d9/945dd90b-2c5b-b8be-4a8d-5e42df0f04a6/9780141901251.jpg/800x1200bb.jpg (store page https://books.apple.com/us/book/the-count-of-monte-cristo/id374209409) |

## Antique shelf (`antiques/`)

The film posters, comic slabs, BYTE cover and museum photos are not free-licensed: each belongs to its rights holder
and is shown here only to depict the item. The punch card photo is CC BY-SA 4.0. All were cropped, resized and
re-encoded to WebP.

| File | Item | Source |
|---|---|---|
| `antiques/poster_fmj.webp` | Full Metal Jacket, 1987 US one-sheet | Posteritati https://posteritati.com/poster/10904/full-metal-jacket-original-1987-us-one-sheet-movie-poster : https://cdn.posteritati.com/posters/000/000/072/504/full-metal-jacket-lg-web.jpg |
| `antiques/poster_starwars.webp` | Star Wars, 1977 Style A first printing (77/21-0) | Sotheby's https://www.sothebys.com/en/buy/_tom-jung-vintage-star-wars-movie-poster-2b25 : https://sothebys-md.brightspotcdn.com/92/ff/f6cc514d45c9a41e7608a873b46a/tom-jung-vintage-star-wars-movie-poster-2b25.jpg |
| `antiques/poster_superman.webp` | Superman, 1978 US one-sheet (regular theatrical), Bob Peak | Posteritati https://posteritati.com/poster/27726/superman-original-1978-us-one-sheet-movie-poster : https://cdn.posteritati.com/posters/000/000/079/589/superman-full.jpg |
| `antiques/slab_ms5.webp` | Marvel Spotlight #5 (1972), CGC 9.6 | Quality Comix https://www.qualitycomix.com/comics/item/453426/marvelspotlight5cgcnm961stappearanceghostriderploogcover : https://storage.googleapis.com/qc-website/size_f/item-453426.jpg |
| `antiques/slab_asm129.webp` | The Amazing Spider-Man #129 (1974), CGC 9.8 | ComicConnect https://www.comicconnect.com/item/968102 : https://www.comicconnect.com/coverimages/gallery/ama1.42853.jpg |
| `antiques/dday_map.webp` | "Canadian Assaults D-Day: Map 2" | Canadian War Museum 19980056-271, https://www.warmuseum.ca/collections/archive/3134658 : https://www.warmuseum.ca/ke/_resources/5893886/19980056-271-cmhsize-large.jpg (ruler cropped off) |
| `antiques/bond.webp` | Victory Bonds poster, "Help Finish the Job", Franklin Arbuckle | Canadian War Museum 19750317-099, https://www.warmuseum.ca/collections/artifact/1024664 : https://www.warmuseum.ca/ke/_resources/5749990/19750317-099-cmhsize-large.jpg |
| `antiques/osborn_vc.webp` | Victoria Cross medal set, CSM John Robert Osborn | Canadian War Museum 19950061-001, https://www.warmuseum.ca/collections/artifact/1126270 : https://www.warmuseum.ca/ke/_resources/5818491/19950061-001-cmhsize-large.jpg (white background removed) |
| `antiques/note.webp` | $5 note, 1937 series, overprinted SPECIMEN | Source: Bank of Canada. https://www.bankofcanadamuseum.ca/collection/images/1992,0037,00299,000,a1,2d0070.jpg (reproduction rules: https://www.bankofcanada.ca/banknotes/using-bank-note-images/) |
| `antiques/byte.webp` | BYTE, issue #1, September 1975 | DigiBarn https://www.digibarn.com/collections/mags/byte-covers/BYTE-1975-09-cov1.jpg |
| `antiques/punchcard.webp` | IBM 5081 punch card | Rjluna2, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), cropped: https://commons.wikimedia.org/wiki/File:Blank_ibm_5081_punch_card.jpg |

Modelled in 3D, no image used. The watches are shown at twice life size; the chip is true to size. References:

- Audemars Piguet Royal Oak 5402ST: https://jewelry.ha.com/itm/timepieces/wristwatch/audemars-piguet-finely-preserved-and-important-royal-oak-ref-5402st-jumbo-circa-1989/a/5540-54153.s
- Cartier Tank Louis: https://jewelry.ha.com/itm/timepieces/wristwatch/cartier-18k-yellow-gold-vintage-tank-louis/a/5556-54046.s
- Waltham pocket watch: https://jewelry.ha.com/itm/timepieces/wristwatch/waltham-finely-preserved-14k-watch-circa-1901/a/21160-12091.s
- Intel C4004: https://commons.wikimedia.org/wiki/File:Intel_C4004_.gif and https://collection.sciencemuseumgroup.org.uk/objects/co523245

## Sports screen (`sports/`)

| File | What | Source |
|---|---|---|
| `sports/rb22.webp` | Red Bull RB22, Max Verstappen, Spa-Francorchamps 2026 | Der Alf, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), cropped: https://commons.wikimedia.org/wiki/File:F1_2026,_Red_Bull_Racing,_Red_Bull_RB22,_Max_Verstappen,_Spa_Francorchamps_(55425736764)_(cropped).jpg |
| `sports/nfl-logos.webp` | The 32 team logos (trademarks of the teams and the NFL) | ESPN: `https://a.espncdn.com/combiner/i?img=/i/teamlogos/nfl/500/<team>.png&h=200&w=200` |
| `sports/snapshot.json` | Pole lap, 2025 Abu Dhabi GP | Telemetry: OpenF1 https://api.openf1.org/v1 (session 9835, driver 1). Lap number, time and sectors: FIA sheet https://api.fia.com/sites/default/files/2025_24_uae_f1_q0_timing_qualifyingsessionsectoranalysis_v01.pdf |
| `sports/snapshot.json` | NFL, as of December 23, 2026 | Standings and seeds: https://site.api.espn.com/apis/v2/sports/football/nfl/standings?season=2026 , seeds checked against https://www.foxsports.com/stories/nfl/nfl-playoff-picture-afc-nfc-seeds-week-15-begins . Trades: https://www.nfl.com/news/nfl-trade-deadline-track-every-move-since-start-of-2026-regular-season |
