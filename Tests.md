# Retro Moto playtest

[Player guide](README.md) · [Sunspoke overtake](design/sunspoke.gif) · [Triple boost](design/combos.gif) · [Two finishes](design/finishes.png)

The cartridge and the ROM in the web export each passed 17 PyBoy test suites. Tests used controller inputs with isolated game saves. The offline browser edition passed a separate Binjgb WebAssembly test covering boot, keyboard control, turbo, save recovery and restricted storage.

## Audio controls

[The new audio row in Rider Guide](design/sound.png) previews the three modes. The stereo test measured output on both channels at the title, after Select on Home and Rider Guide, and in a race. A Sound Off preview silenced both channels. Cancel restored music. Saving mute showed the home indicator and kept both channels silent on the next boot. FX Only produced a confirmation chime and went quiet while idle. A canceled preview and an unchanged confirmation left the save counter alone.

## Racing

| Check | Observed on both builds |
| --- | --- |
| Live position | The Sunspoke Open pass went from 4/4 through 3/4 and 2/4 into 1/4. Solo play kept its lap and speed display. |
| Finish order | The faster run won with gold. After a delayed start, a rival won and the player took fourth with a silver time medal. Cup points still depended on time. |
| Drafting | On a flat course with B released, changing lanes at DRAFT READY covered 87 pixels in 30 display frames versus 67 while staying behind. Leaving early canceled the draft. |
| Perfect landings | Three clean kickers filled all three chevrons. The bike reached 104 km/h for 60 ticks with no heat gain, including when holding B. A miss, a crash, a restart or a cutout broke the chain. |
| Rivals | Four different helmet patterns and palettes appeared on the grid. The initial position matched the relative positions of the four bikes. [Meet Jet, Vex and Moss](design/lineup.png). |

## Contacts and recovery

Each set of 24 approaches varied the length of a pause. The test checked the message and which bike fell. These are observed counts per build. A light side scrape caused a single bump and the passing bike returned to full speed.

| Hard contact | Both upright | Rival fell | Player fell |
| --- | ---: | ---: | ---: |
| Player caught a rival | 10 | 5 | 9 |
| Rival caught the player | 9 | 15 | 0 |

[Compare a scrape with a rival crash](design/contacts.gif). In separate wheelie tests, 18 of 24 nose-high landings stayed upright on fresh boots. All four neutral landings were clean. All four extreme nose-down approaches crashed. Crash recovery took 81 frames with A held, 44 with repeated A taps and 41 with B held.

## Two-lap time trials

These runs held A and pulsed B for 72 frames every 150 frames. Both builds returned the same results.

| Class | Track | Medal | Time | Bronze |
| --- | --- | --- | ---: | ---: |
| Open | Sunspoke | Gold | 0:27.25 | 0:39.00 |
| Open | Pinecrest | Gold | 0:31.20 | 0:42.00 |
| Open | Neon Pier | Gold | 0:34.65 | 0:45.00 |
| Open | Ember Pass | Gold | 0:39.05 | 0:49.00 |
| Open | Skyway | Gold | 0:42.46 | 0:54.00 |
| Pro | Sunspoke | Bronze | 0:30.01 | 0:33.00 |
| Pro | Pinecrest | Bronze | 0:32.80 | 0:36.00 |
| Pro | Neon Pier | Bronze | 0:38.58 | 0:40.00 |
| Pro | Ember Pass | Bronze | 0:40.50 | 0:44.00 |
| Pro | Skyway | Silver | 0:42.35 | 0:47.00 |

[See the recorded results](tests/runs.png). Both Cup classes, failed rounds and retries, trophy counts, two-player handoff, ties and rematches passed. Additional tests covered the title, menus, sound, steering, jump bypass, whoops, heat warning, cooling, crashes, track editing, cold starts, legacy saves and recovery from a damaged save.

## Build checks

Both ROMs passed header and global checksum verification. The offline file contains the exact web ROM and emulator. The full Chromatic preview opened at the title screen. The GB Studio build logged a Node DEP0190 deprecation warning. Physical cartridge operation and touchscreen play remain unverified.

| File | SHA-256 |
| --- | --- |
| Game Boy Color cartridge | 49ce1c18cfa2c7d87c2f7a58df3855e1e087c2a454b33c4154c6d3dbd3d35f42 |
| Web and offline ROM | a518008f990265460d6b4fde7a83ea6a31c4bbecab0283e403f1383b8983780e |
