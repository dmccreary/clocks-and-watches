# Speaker Purchasing Guide

This page compares the speakers we have bought for clocks and watches kits.
Most of these kits play sound through a MAX98357A I2S amplifier driven by a Raspberry Pi Pico.

[AliExpress](https://www.aliexpress.us/) is the preferred source. eBay is useful when you need parts quickly, but it is often several times more expensive.

Prices below were checked on November 29, 2026. They are approximate and change often.

## Summary

| Part | Size | Impedance / Power | Approx. price each | Best use | Source |
|---|---|---|---:|---|---|
| [3525/2535 square cavity speaker](#3525-cavity-speaker) | 3525/2535 cavity | 4 Ω 3 W or 8 Ω 2 W | about $1.10 in packs; $2.45 for one | Default kit speaker | AliExpress |
| [2831 / 3128 / 3525 cavity speaker](#2831-cavity-speaker) | 2831, 3128, or 3525 | 4 Ω or 8 Ω, 3 W | $1.68 to $2.85, depending on variant | Cavity speaker with port or Dupont options | AliExpress |
| [2030/2535 mini TV driver](#2030-tv-driver) | 2030/2535 open frame | 4 Ω 3 W or 8 Ω 2 W | $0.77 to $0.91 | Lowest-cost option if you add a box | AliExpress |
| [40 mm round speaker](#40mm-round-speaker) | 40 mm, 36 mm magnet | 4 Ω 3 W | about $5.10 with shipping | Fullest sound, when you need parts fast | eBay |
| [3-inch piezo horn tweeter](#piezo-horn-tweeter) | 3 inch | not listed | about AU $9.31 | Loud alarm tones or chimes only | eBay (listing ended) |
| [1511 micro speaker, wired](#1511-micro-speaker) | 15 × 11 × 3.5 mm | not listed | about $1.38 | Watches and other tight builds. **UNTESTED** | AliExpress |

## 3525/2535 Square Ultra-Thin Cavity Speaker { #3525-cavity-speaker }

![A 3525/2535 square ultra-thin cavity speaker with an enclosed housing and two wire leads](../img/speaker-3525-cavity-8ohm-2w.jpg){ width="400" }

This is the default speaker for our kits, including the [Study Buddy](../kits/study-buddy/index.md). It is a small enclosed cavity speaker with an internal magnet, sold by **Tools-Electronics Store** on AliExpress.

### Specs

- Size: 3525/2535 square ultra-thin cavity
- Impedance and power: **4 Ω 3 W** or **8 Ω 2 W**, depending on the variant
- Sensitivity: 89 dB
- Response: full range to 20 kHz
- Construction: internal magnet, enclosed cavity

### Listing and price

[AliExpress listing](https://www.aliexpress.us/item/3256807204066808.html). The 4 Ω 3 W single-piece option was **$2.45**. The same listing sells packs of 1, 5, 10, and 20.

The coding-club parts list records the 3525 8 Ω 2 W version at **$0.58** each.

### What we paid

- September 1, 2026: one 10-pack of the 8 Ω 2 W version for **$10.77**
- October 6, 2026: three 5-packs of the 8 Ω 2 W version at **$5.49** each, **$17.87** total

That works out to about **$1.10** each when buying in packs.

### Pros and cons

- **Pros:** Enclosed cavity, so it sounds better than a bare driver. A known fit with the MAX98357A. Inexpensive in packs, and easy to wire with leads.
- **Cons:** It is a small, clear speaker, not a full-range hi-fi driver. It will not make much deep bass.

### Recommended kit use

Use this as the **default kit speaker**. Prefer the 8 Ω 2 W version for student builds. It is a safer, quieter load for the MAX98357A than the 4 Ω version.

## 2831 / 3128 / 3525 Ultra-Thin Cavity Speaker { #2831-cavity-speaker }

![A 2831 ultra-thin cavity speaker with a small front port and wire leads](../img/speaker-2831-cavity-3w.jpg){ width="400" }

Another enclosed cavity speaker from **Tools-Electronics Store**. The same listing covers several sizes and connector options.

### Specs

- Sizes: 2831, 3128, or 3525
- Impedance and power: **4 Ω or 8 Ω, 3 W**, depending on the variant
- Connector options: a 2.0 mm port, a 1.25 mm port, or Dupont terminals

!!! warning "Check the label"
    The listing title says 4 Ω, but some variants are marked 8 Ω. Check the option you are ordering, and check the label when the parts arrive.

### Listing and price

[AliExpress listing](https://www.aliexpress.us/item/3256805513376202.html). The 3525 8 Ω 2 W 2.0-port variant was **$1.68**.

### What we paid

October 11, 2026: five **2831 8 Ω 3 W** speakers with the 2.0 mm port at **$2.85**, for an order total of **$15.47**.

### Pros and cons

- **Pros:** Enclosed cavity. Several size options. The Dupont-terminal variant is handy for breadboards, because students can plug the speaker in without soldering or clipping leads.
- **Cons:** The title and the variant can disagree about impedance, so it is easy to order the wrong one.

### Recommended kit use

A good backup to the 3525 default, especially if you want the Dupont connector for classroom breadboards. Confirm the impedance before you buy.

## 2030/2535 Mini TV Speaker Driver { #2030-tv-driver }

![A 2030/2535 open-frame mini TV speaker driver with no enclosure](../img/speaker-2030-tv-driver-4ohm-3w.jpg){ width="400" }

This is a bare speaker driver with no enclosure, sold by **TOAO Store** on AliExpress. It is the cheapest option on this page, but it needs a box or baffle to sound decent.

### Specs

- Size: 2030/2535 mini TV speaker driver
- Impedance and power: **4 Ω 3 W** or **8 Ω 2 W**
- Construction: open frame, no enclosure

### Listing and price

[AliExpress listing](https://www.aliexpress.us/item/3256805106438210.html). The 8 Ω 2 W option was **$0.77**.

### What we paid

October 11, 2026: ten **4 Ω 3 W** drivers at **$0.91** each, in an order totaling **$18.70**.

### Pros and cons

- **Pros:** Lowest unit price. Fine if you are already designing a case that can hold the driver.
- **Cons:** No enclosure of its own. Without a box or baffle, the sound is thin. Not the best first speaker for a student kit.

### Recommended kit use

Use this when cost matters and the kit already has a case or baffle. For a first classroom kit, prefer an enclosed cavity speaker such as the 3525.

## 40 mm Round Speaker { #40mm-round-speaker }

![A 40 mm round speaker with a 36 mm magnet and two solder lugs](../img/speaker-40mm-round-4ohm-3w.jpg){ width="400" }

A larger round speaker with solder lugs, sold on eBay by **Czb Electronic**. This is the fullest-sounding speaker we have bought, and also the most expensive.

### Specs

- Size: 40 mm round, with a 36 mm magnet
- Impedance and power: **4 Ω 3 W**
- Connections: solder lugs

### Listing and price

[eBay listing](https://www.ebay.com/itm/145433976851). The listed price was **$4.10** plus **$5.75** shipping.

### What we paid

October 2, 2026: four speakers for **$20.41**.

### Pros and cons

- **Pros:** The fullest sound of the speakers on this page. Useful when you need parts quickly from eBay.
- **Cons:** About five times the cost of the AliExpress cavity speakers. Solder lugs are less convenient for breadboard kits than leads or Dupont connectors.

### Recommended kit use

A good choice for a larger clock that can fit a 40 mm driver and where richer sound is worth the extra cost. Use eBay only when you need parts fast. For routine kit buying, stay with AliExpress.

## 3-inch Piezo Horn Tweeter { #piezo-horn-tweeter }

![A 3-inch piezo horn tweeter](../img/speaker-piezo-tweeter-3in.jpg){ width="400" }

A piezo horn tweeter sold on eBay by **dilux73**. The listing has ended, so this section is here as a record of what we bought and what it is good for.

### Specs

- Size: 3 inch piezo horn tweeter
- Impedance and power: not listed
- Response: high frequencies only

### Listing and price

The eBay listing has ended. There is no current price to report.

### What we paid

January 21, 2025: two tweeters for **AU $18.62**.

### Pros and cons

- **Pros:** Loud, piercing high-frequency output. Good for alarm tones and chimes.
- **Cons:** It cannot reproduce voice or music well. It is not a substitute for a normal speaker on the MAX98357A.

### Recommended kit use

Do **not** use this as the main voice or music speaker with a MAX98357A. It can work as a dedicated alarm or chime transducer, alongside a normal speaker, if a kit needs a very loud beep.

## 1511 Rectangular Micro Speaker { #1511-micro-speaker }

!!! warning "UNTESTED"
    We have not yet tried this speaker with the MAX98357A or in a clocks-and-watches kit. Treat everything below as a purchasing note, not a tested recommendation.

![Two wired 1511 micro speakers, labeled 15x11x3 and 15x11x3.4, each with a pair of lead wires](../img/speaker-1511-micro-wired.png){ width="640" }

*The wired 15×11×3 mm and 15×11×3.4 mm versions. Pick a variant with lead wires, not spring contacts or flex pads.*

A very small rectangular speaker from **JCD ALL Store** on AliExpress. It is meant for watches and other size-constrained builds, such as an optional part on the [Study Buddy](../kits/study-buddy/index.md) and [Big Round Speaker Clock](../kits/big-round-speaker-clock/index.md) kits.

### Specs

- Size: 15 × 11 × 3.5 mm (1511)
- Impedance and power: **not listed**. These parts are often 8 Ω and well under 1 W, but that is not stated on the listing, so treat it as unknown until we measure one.
- Connections: many "color" options (NO.1 through NO.17). Some are phone-specific and may have spring contacts or flex pads instead of wires. **Pick a wired-lead variant.**

### Listing and price

[AliExpress listing](https://www.aliexpress.us/item/3256810014429060.html). A 2-pack was **$2.75**, or about **$1.38** each. Packs drop to **$2.49** when you buy five or more.

### What we paid

We have not purchased this speaker yet.

### Pros and cons

- **Pros:** Small enough for a watch or a tight badge-style case. Wired versions can connect to the MAX98357A outputs the same way as the kit speakers.
- **Cons:** Untested. Impedance and power are not listed. A cone this small moves very little air, so expect it to be quieter, with weak bass. If it is under 1 W, keep the MAX98357A gain and volume low so the amplifier does not overpower it.

### Recommended kit use

Only for watches and other builds where size matters more than sound. Keep it optional until we have tested it. For a standard classroom kit, use the 3525 cavity speaker instead.

## Choosing a Speaker { #choosing-a-speaker }

1. **Start with the 3525 cavity speaker** unless the case is too small to fit it, or you already have a box for a bare driver.
2. **4 Ω vs 8 Ω.** At 5 V, the MAX98357A can drive more power into 4 Ω. 8 Ω is the safer, quieter choice for student kits, and it is less likely to push a small speaker past its rating.
3. **Enclosed cavity speakers sound better than bare drivers.** A bare driver such as the 2030/2535 needs a box or baffle. The 3525 and 2831 already have a small enclosure.
4. **Prefer leads or Dupont connectors** for student kits. Leads are easy to clip or solder to the amplifier outputs. Dupont terminals plug straight into a breadboard. Solder lugs are fine for a finished build, but they slow a classroom down.
5. **Buy from AliExpress** for routine orders. Use eBay when you need parts quickly, and expect to pay more.
6. **Keep the volume down on tiny speakers.** Until the 1511 is tested, treat it as a low-power part and keep the MAX98357A gain and volume low.
