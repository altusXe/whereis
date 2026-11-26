# 05 - Sourcing: 1 kW servo drive kits (torque mode, STO) and accessories

Research date: 2026-11-26. Search-snippet based (WebSearch, standard mode). No product page was opened in full, so every spec below is as shown in search snippets unless marked otherwise. Anything not confirmed is marked **unverified**.

Key caveat: none of the search results confirmed analog ±10 V torque mode **and** STO together on a 1 kW 80 mm kit with a price. Treat the kit rows as leads to check, not as a verified shortlist.

## A. Drive kits (1 kW, 220-230 V single-phase)

| # | Brand / model | Kit or drive only | Rated / peak torque | Rated / max rpm | Encoder | Analog torque mode (±10 V) | STO | Dyn. brake / ext. resistor | Price (USD unless noted) | Source / date | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Leadshine EL8-RS1000F (driver only) | Driver only, needs 1 kW motor | not in snippet | not in snippet | not in snippet | Snippet says "torque control" among modes; ±10 V not confirmed | Yes, "STO with SIL3" per snippet | not in snippet | $199.00 (snippet; price may be a generic placeholder across Leadshine pages) | https://www.leadshine.com/product-detail/EL8-RS1000F.html ; https://www.leadshine.com/product-detail/EL7-RS1000P.html | Partly unverified. Best STO lead, but motor not yet paired |
| 2 | Leadshine EL7-RS1000P (driver only) | Driver only | not in snippet | not in snippet | not in snippet | Not confirmed | Not confirmed | not in snippet | Not found | https://www.leadshine.com/network-detail/servo-motor/servo/EL7-RS1000P.html | Unverified. Snippet: 220 V, 1 kW, Modbus / pulse-dir / analog I/O |
| 3 | Leadshine EL7-D1000Z | Driver | - | - | - | No (pulse control only per snippet) | Not confirmed | - | $199.00 (snippet, see note above) | https://leadshine.com/product-detail/EL7-D1000Z.html | Excluded: no analog torque mode |
| 4 | Leadshine EL7-EC1000F | Driver (EtherCAT) | - | - | - | No (EtherCAT control) | Not confirmed | - | Not found | https://leadshine.com/product-detail/EL7-EC2000F.html (family page) | Excluded for analog torque |
| 5 | Delta ASD-B3A-1021-L (drive only) | Drive; motor sold separately | - | - | - | Not confirmed for 1 kW (200 W ASD-B3 snippet mentions analog voltage control, different model) | Yes, per DigiKey listing snippet | not in snippet | $583.86 (DigiKey Austria page, currency/region unclear) | https://www.digikey.at/en/products/detail/delta-electronics-industrial-automation/ASD-B3A-1021-E/21778347 (family listing; -L variant on DigiKey India/Denmark pages) | Unverified torque mode. Zero immediate stock on snippet |
| 6 | Delta ECM-B3M-CA1010RS1 (motor, no brake) | Motor | - | - | - | - | - | - | $710.31 (DigiKey Austria) | https://www.digikey.at/en/products/detail/delta-electronics-industrial-automation/ECM-B3M-CA1010RS1/21778349 | Motor only, zero stock on snippet. Total Delta drive+motor ≈ $1,294 before accessories (unverified, mixed currencies) |
| 7 | Delta ASD-B2-1021-B (drive) | Drive; ECMA motor separate | - | - | - | Not confirmed (listing does not show ±10 V) | Not confirmed | - | ¥6,574.22 (qty 4) per DigiKey China, incl. 13% VAT; no USD price found | https://www.digikey.cn/en/products/detail/delta-electronics-industrial-automation/ASD-B2-1021-B/9861903 | Unverified. Currency and region mismatch |
| 8 | JMC 80JASM510230K-17BCD + JAND10002-20B (JASD series) | Complete kit (motor + drive) | 3.18 N·m (per listing) | 3000 rpm (per listing) | 17-bit (per listing) | **Unverified.** JASD manual snippet does not show torque or analog sections | **Unverified** | not in snippet | $254.00 (eBay, seller TOPCNC, "new, 10+ available") | https://www.ebay.com/itm/264754009188 ; JASD manual: https://www.cncwiki.org/images/e/ea/JMC_JASD_Series_Servo_Drive_User_Manual_%28v1.0%29.pdf | Cheapest complete kit found, but specs unconfirmed |
| 9 | Generic 1 kW 80 mm 220 V kit, Alibaba ASD2100 | Complete kit | - | - | - | Not confirmed | Not confirmed | - | $175.75 (1-9 pcs) to $166.25 (100-999 pcs) | https://www.alibaba.com/product-introduction/High-Performance-Servo-Motor-Driver-Kit_1600610178738.html | Unverified, bulk-priced, vendor unknown |
| 10 | Generic 1 kW 80 mm kit, RATTMMOTOR YPMC-1000W (manual) | Kit | - | - | - | Manual says torque is typically set by analog voltage input | Not mentioned | - | not found | https://manuals.plus/asin/B0CSBVFHMD | Unverified |
| 11 | Leadshine / JMC / Rtelligent / Kinco / Inovance SV660 / Teco / StepperOnline T6 | - | - | - | - | - | - | - | - | - | **Not confirmed.** Searched Rtelligent and StepperOnline and JMC; no matching 1 kW torque-mode + STO kit with price surfaced |

Notes on the drives:
- The eBay JMC kit ($254) and the Alibaba kit (~$166-176) are the cheapest kits found, but neither listing confirms analog ±10 V torque or STO.
- A supplier listing shows a 1 kW driver with ±10 V torque and speed command inputs (model EP3-GL7A5, goldsupplier.com, 7.5 A). Vendor and STO unconfirmed, so it is not in the table above.
- Delta's own drive+motor pair is the most documented option, but the price is high and stock was zero on the snippets.

## B. Accessories

| Item | Model / part | Spec check | Price | Source | Status |
|---|---|---|---|---|---|
| (a) 50 Ω 500 W aluminium-housed braking resistor | **No match found.** | Festo CACR-LE2-50-W500 is 50 Ω but rated 200 W (despite "W500" in name). Riedon BRS200-50RJ1 is 50 Ω, 200 W. RS PRO 500 W aluminium resistors exist at 2.2, 4, 8, 12, 16, 25 Ω, not 50 Ω | Festo: £146.38 ex VAT (RS UK), £175.66 inc VAT. Riedon: $5.47 (Arrow, page cluttered, unverified). RS PRO 500 W: ~£74-77 ex VAT (UK), ~$173 ex GST (AU), €86 ex VAT (IE) | Festo: https://uk.rs-online.com/web/p/motor-accessories/0351408 ; Riedon: https://www.arrow.com/en/products/brs200-50rj1/riedon ; RS PRO 16 Ω example: https://uk.rs-online.com/web/p/chassis-mount-resistors/1852304 | **Unverified / not found at spec.** Options: 50 Ω 200 W (Festo/Riedon) or a 500 W value near 50 Ω with a different ohm rating. Check the drive's minimum resistance before choosing |
| (b) Dual-channel safety relay, Pilz PNOZ s3 | Standard screw terminal: **750103** (24 V DC, 2 N/O). Spring-loaded: **751103** (PNOZ s3 C, 24 V DC, 2 N/O). Both Cat 4 / PL e per snippets | Part numbers 750103 and 751103 are different products; RS stock 0156083 / 1919855 are RS's own numbers | 750103: £161.50 ex VAT (RS UK, https://uk.rs-online.com/web/p/safety-relays/0156083); $443.64 ex GST (RS NZ); €317.99 incl. tax (aio.lv, https://aio.lv/en/product--pilz-750103--12469009.md). 751103: $243.53 (Wolf Automation, https://www.wolfautomation.com/safety-devices/751103/). eBay 751103 listings ~$75-$180, some used | Listed prices vary widely; eBay is not an authorised channel. Confirm current price with a distributor. Unverified for current date |
| (c) 3-pole 25 A contactor, 24 V DC coil, aux contact | Schneider LC1D25BL (DigiKey AU): 25 A, 3 NO, 24 V DC coil per title; description says 1 NO + 1 NC aux. Schneider LC1D253BD (RS AU): 24 V DC coil with suppressor, 1 NO + 1 NC aux built-in. Schneider LC1D25BD (Crescent): 24 V DC coil, 3 NO, aux config not shown. c3controls 300-S25N30ZC10 (Alps): 25 A, 24 V DC, aux block sold separately. Wolf Automation $30.18 listing is labelled 24 V 50/60 Hz, i.e. AC coil, **do not buy for DC** | LC1D25BL: AUD 239.39 ex GST (~AUD 263 incl. GST), https://www.digikey.com.au/en/products/detail/schneider-electric/LC1D25BL/22028351 . LC1D253BD: AUD 399.58 ex GST, https://au.rs-online.com/web/p/contactors/2201264 (verify exact URL). c3controls: $59.50 unit (list $152), https://alpscontrols.com/Product/Details/98419 . Crescent LC1D25BD: $259.71, https://www.crescentelectric.com/product/67442/ | Prices in AUD/USD mixed. Coil type and aux config must be checked on the datasheet before ordering. Cheapest DC-coil option with aux: c3controls (+ aux block, price unverified) |

## C. Recommendation (provisional, based on snippets only)

- **Cheapest kit with analog torque mode + STO:** Not confirmed by search. Best lead is **Leadshine EL8-RS1000F** (1 kW driver, STO SIL3, torque control, ~$199 per snippet) plus a separate 1 kW 80 mm motor. The motor, the ±10 V input and the price all need confirmation from Leadshine or a distributor. Delta ASD-B3A-1021 with ECM-B3M-CA1010RS1 is the documented pairing with STO, but totals about $1,294 before accessories, and stock was zero.
- **Cheapest acceptable kit without STO:** **JMC 80JASM510230K-17BCD / JASD kit, $254 (eBay, TOPCNC)**, specs 3.18 N·m, 3000 rpm, 17-bit encoder. Torque mode and STO **unverified**, so before buying, confirm with the seller that the drive has ±10 V torque input, and check the JASD manual's control-mode parameters. The Alibaba 1 kW kit (~$166-176 bulk) is cheaper still, but its vendor is unknown.

## Sources
- https://www.leadshine.com/product-detail/EL8-RS1000F.html
- https://www.leadshine.com/network-detail/servo-motor/servo/EL7-RS1000P.html
- https://www.digikey.at/en/products/detail/delta-electronics-industrial-automation/ASD-B3A-1021-E/21778347
- https://www.digikey.at/en/products/detail/delta-electronics-industrial-automation/ECM-B3M-CA1010RS1/21778349
- https://www.digikey.cn/en/products/detail/delta-electronics-industrial-automation/ASD-B2-1021-B/9861903
- https://www.ebay.com/itm/264754009188
- https://www.cncwiki.org/images/e/ea/JMC_JASD_Series_Servo_Drive_User_Manual_%28v1.0%29.pdf
- https://www.alibaba.com/product-introduction/High-Performance-Servo-Motor-Driver-Kit_1600610178738.html
- https://uk.rs-online.com/web/p/motor-accessories/0351408
- https://www.arrow.com/en/products/brs200-50rj1/riedon
- https://uk.rs-online.com/web/p/chassis-mount-resistors/1852304
- https://uk.rs-online.com/web/p/safety-relays/0156083
- https://www.wolfautomation.com/safety-devices/751103/
- https://aio.lv/en/product--pilz-750103--12469009.md
- https://www.digikey.com.au/en/products/detail/schneider-electric/LC1D25BL/22028351
- https://au.rs-online.com/web/p/contactors/2201264
- https://alpscontrols.com/Product/Details/98419
- https://www.crescentelectric.com/product/67442/iec-contactor-tesys-deca-nonreversing-25a-15hp-at-480vac-up-to-100ka-sccr-3-phase-3-no-24vdc-coil-open-style
