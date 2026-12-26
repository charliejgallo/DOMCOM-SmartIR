# The code library

<!-- Written by tools/build_code_tables.py: do not edit the table by hand. -->

737 device files of 273 brands. Each file has a number, which is what you choose when adding a device.

| Type | Files | Brands | Full table |
|---|---|---|---|
| Air conditioners | 511 | 154 | [Air conditioners](CLIMATE_CODES.md) |
| TVs, audio and video | 173 | 100 | [TVs, audio and video](MEDIA_PLAYER_CODES.md) |
| Fans | 31 | 22 | [Fans](FAN_CODES.md) |
| Lights | 22 | 19 | [Lights](LIGHT_CODES.md) |

- [Finding yours](#finding-yours)
- [Protocols](#protocols)
- [Index by brand](#index-by-brand)
- [Where the files come from](#where-the-files-come-from)

## Finding yours

1. **If you have an infrared receiver**, let Home Assistant [recognise the remote](../README.md#recognising-the-remote): it is the surest way.
2. **Look for the model of the remote**, not only the one of the equipment. It is usually written on the back or inside the battery cover, and many brands share the same remote.
3. **If your model is not listed, try others of the same brand**, starting with the ones that have the same modes and temperatures. You can [try a code](../README.md#trying-the-code) before saving it.
4. **If your brand is not listed**, try the files of other brands with the same protocol: many brands sell equipment made by someone else.

The number is the same whichever transmitter you use, because the codes are converted when they are sent. The exceptions are the files whose protocol says *Radio* or *Xiaomi's own format*.

## Protocols

The protocol is the way a remote writes its orders. Two devices with the same protocol do not always obey the same codes, but they are the best candidates. It was recognised by the shape of the signals, so take it as a guide.

| Protocol | Files | Used for | Brands in the library | Signal |
|---|---|---|---|---|
| NEC | 125 | TVs, audio and video, fans, lights | Acer, Aconic, Apple, Argo, Arlec, Atomberg, AuKing, AWOL, Bauhn, Bomaker, Cambridge Audio, Canon, Clatronic, Clear Touch, Closunt, Continental Edison, Dialog, DynaScan, Edifier, elWron, Emerson, Epson, Europace, Fevislight, Fosi Audio, FPD, Gaimoo, GE, Grundig, Harman Kardon, Hisense, Hitachi, HLKZine, i3-Technologies, Insignia, JBL, JVC, Kaleidescape, Kanto, Kenwood, Kivi, Kmouk, Kogan, LG, Livarno, Logitech, Magnavox, Manhattan, Matchless, Microlab, Montgomery Ward, Moredig, Nakamichi, NEC, Newline, Noma, Onkyo, OPTOMA, Orient, Philips, Planar, Polk Audio, Promethean, Putrims, RME, Sanyo, Sibrille, Silver, Silvercrest, SMSL, Starwind, Super Fan, Takizumi, TCL, Teac, Tesla, Teufel, Tevion, Thonet & Vander, Thunrlge, Top House, Toptro, Toshiba, Totalplay, TV89, Tween Light, Ultimea, Vizio, Wanbo, Xoro, Yaber, Yamaha, Yoton, ZTE | 32 bits; the most common in remotes of every kind |
| Coolix | 52 | air conditioners | Actron, Alliance, Apton, Ariston, Beko, Bosch, Carrier, Daitsu, Electra, Electrolux, ELGIN, Fisher, Galletti, Hermann Saunier Duval, HTW, Kaden, Kaysun, Kelvinator, Komeco, Lennox, Midea, Mirage, Rotenso, ROYAL, Samsung, Springer, Tornado, Whynter, Yamato | 24 bits, each byte followed by its opposite, usually sent twice |
| Gree | 49 | air conditioners | Aeronik, Beko, Cooper & Hunter, Daikin, Daitsu, Electrolux, Flouu, General Climate, General Electric, Gree, Hommer, Junkers, Kelvinator, Kolin, Lennox, Noblex, Samsung, Saunier Duval, Sigma, Tadiran, Tosot, Toyotomi, Trotec, Vaillant, Viessmann, Vortex, Whirlpool, Zanussi | 35 + 32 bits, once or twice |
| Electra / AUX | 38 | air conditioners | AEG, Aokesi, AUX, Ballu, BAXI, Beko, Casper, Della, DeLonghi, Elco, Electra, Electrolux, ELGIN, FanWorld, Fisher, General Electric, Hyundai, KOREL, Mundoclima, PARKAIR, Samsung, Sendo, Tornado, VS, Zephir | 104 bits; starts with `C3` |
| Daikin | 32 | air conditioners | Daikin | Two or three frames; the first bytes are `11 DA` |
| Fujitsu | 32 | air conditioners | Fuji, Fujitsu, General Electric, Hisense, Teco | Starts with `14 63`; 120, 128 or 144 bits |
| Mitsubishi Electric | 31 | air conditioners | Daikin, Mitsubishi, Mitsubishi Electric, Mitsubishi Electric Starmex | 144 bits; starts with `23 CB 26` |
| Whirlpool / Hisense | 21 | air conditioners | BGH, Consul, Endesa, Generic, Hisense, Hitachi, Hwarin, IGC, Tornado, Whirlpool | 48 + 64 + 56 bits; starts with `83 06` |
| TCL 112 | 19 | air conditioners | Agratto, Best, Cecotec, Daitsu, Devanti, ECA, Family, HappyTree, Hyundai, Mystery, Pioneer, ROYAL, TCL, Trane | 112 bits, in two different messages |
| RC5 | 18 | TVs, audio and video | Andersson, Bush, Cambridge Audio, Crown, i-CAN, MAG, Marantz, Noblex, OKI, Philips, SEG, Technika, TurboX | Philips, 14 bits; one of them alternates with each press |
| TCL 112 / Mitsubishi 112 | 18 | air conditioners | Akai, Beko, Black + Decker, Bora, Danby, DeLonghi, Dimplex, Erisson, Fedders, Galanz, Hitachi, Hualing, Mitsubishi Electric, Simbio, Sintech, Yamatsu | 112 bits; starts with `23 CB 26 01` |
| LG | 16 | air conditioners | Friedrich, LG | 28 bits |
| Midea | 15 | air conditioners | Blueridge, Carrier, Danby, EcoAir, Goodman, Insignia, Midea, Pioneer, Senville, Sungold, Toshiba, Trotec | 48 bits, usually sent again with the opposite bits |
| Panasonic | 15 | air conditioners | Panasonic | 64 + 152 bits; starts with `02 20 E0 04` |
| Hitachi | 14 | air conditioners | Hitachi, LG, Riello | Starts with `01 10`; from 224 to 344 bits |
| Xiaomi's own format | 14 | air conditioners | ChangHong, Chigo, Daikin, Fujitsu, Gree, LG, Midea, Mitsubishi Electric, Samsung, TechnoLux | Compressed: only for a Xiaomi transmitter |
| Samsung 32 | 13 | TVs, audio and video | JVC, LG, Roberts, Samsung, Teac | 32 bits, with the address sent twice |
| Samsung | 12 | air conditioners | Hyundai, Samsung | Frames of 56 bits; starts with `02 92` or `02 B2` |
| Symphony | 11 | fans, lights | Argo, DCG, Hyundai, Lucci Air, Mallory, Pacific, SMC, Westinghouse | 12 bits, repeated |
| Toshiba | 11 | air conditioners | Carrier, Lennox, Toshiba | 72 or 80 bits, sent twice; starts with `4F B0` |
| Daikin 64 | 10 | air conditioners | Carrier, Daikin, Pearl, Unionaire | 64 bits |
| Kaseikyo | 9 | TVs, audio and video, fans | Denon, KDK, Mitsubishi, Panasonic | 48 bits or more; used by Panasonic and Denon |
| Radio | 9 | fans, lights | Acorn, Harbor Breeze, Kaze, Kendal, Lucci Air, Taobao, ThreeSixty Fans | Radio, not infrared: only for the Broadlink models that send it |
| Sony | 9 | TVs, audio and video | Sony | 12, 15 or 20 bits |
| Mitsubishi Heavy 152 | 8 | air conditioners | Mitsubishi Electric, Mitsubishi Heavy, Mitsubishi Heavy Industries | 152 bits; starts with `52 AE C3` |
| Mitsubishi Heavy 88 | 7 | air conditioners | Mitsubishi Heavy, Panasonic | 88 bits; starts with `52 AE C3` |
| Haier | 6 | air conditioners | Beko, FUJIKO, General Electric, Haier | 112 bits |
| Pioneer | 6 | TVs, audio and video | Pioneer | 32 bits, like NEC with another carrier and repeated |
| RC6 | 6 | TVs, audio and video | Philips, QNAP, Sky | Philips, 20 bits or more; one of them alternates with each press |
| Sharp | 5 | air conditioners | Bosch, Sharp | 104 bits; starts with `AA 5A CF` |
| RCA | 4 | TVs, audio and video | TCL, Thomson | 24 bits |
| Airton | 2 | air conditioners | AquaThermal, Winia | 56 bits |
| Haier 176 | 2 | air conditioners | Haier, Riello | 176 bits |
| Sanyo 152 | 2 | air conditioners | Panasonic, Sanyo | 152 bits |
| JVC | 1 | TVs, audio and video | JVC | 16 bits |
| Mitsubishi Electric 136 | 1 | air conditioners | Mitsubishi Electric | 136 bits; starts with `23 CB 26` |

In the other 94 files the protocol was not identified. They work the same: the signals are sent as they were captured.

## Index by brand

| Brand | Air conditioners | TVs, audio and video | Fans | Lights |
|---|---|---|---|---|
| Acer | – | [3000](../codes/media_player/3000.json) | – | – |
| Aconic | – | – | – | [1070](../codes/light/1070.json) |
| Acorn | – | – | [1020](../codes/fan/1020.json) | – |
| Actron | [1140](../codes/climate/1140.json) | – | – | – |
| AEG | [2720](../codes/climate/2720.json), [9300](../codes/climate/9300.json) | – | – | – |
| Aeronik | [2000](../codes/climate/2000.json) | – | – | – |
| Agratto | [2980](../codes/climate/2980.json) | – | – | – |
| AirNova | [9301](../codes/climate/9301.json) | – | – | – |
| Akai | [1440](../codes/climate/1440.json), [1441](../codes/climate/1441.json) | – | – | – |
| Alliance | [1460](../codes/climate/1460.json) | – | – | – |
| Andersson | – | [1440](../codes/media_player/1440.json) | – | – |
| Aokesi | [1920](../codes/climate/1920.json) | – | – | – |
| Apple | – | [3001](../codes/media_player/3001.json) | – | – |
| Apton | [2680](../codes/climate/2680.json) | – | – | – |
| AquaThermal | [3160](../codes/climate/3160.json) | – | – | – |
| Argo | [3140](../codes/climate/3140.json) | – | [1180](../codes/fan/1180.json), [1181](../codes/fan/1181.json), [1182](../codes/fan/1182.json) | – |
| Ariston | [2020](../codes/climate/2020.json) | – | – | – |
| Arlec | – | – | – | [3000](../codes/light/3000.json) |
| Atomberg | – | – | [1160](../codes/fan/1160.json), [1170](../codes/fan/1170.json), [1171](../codes/fan/1171.json), [1175](../codes/fan/1175.json) | – |
| AuKing | – | [3002](../codes/media_player/3002.json) | – | – |
| AUX | [1960](../codes/climate/1960.json), [1961](../codes/climate/1961.json), [1962](../codes/climate/1962.json), [1963](../codes/climate/1963.json), [1964](../codes/climate/1964.json) | – | – | – |
| AWOL | – | [3003](../codes/media_player/3003.json) | – | – |
| Ballu | [1800](../codes/climate/1800.json) | – | – | – |
| Bauhn | – | [1340](../codes/media_player/1340.json) | – | – |
| BAXI | [2380](../codes/climate/2380.json) | – | – | – |
| Beko | [1600](../codes/climate/1600.json), [1601](../codes/climate/1601.json), [1602](../codes/climate/1602.json), [1603](../codes/climate/1603.json), [1604](../codes/climate/1604.json), [8212](../codes/climate/8212.json) | – | – | – |
| Best | [2920](../codes/climate/2920.json) | – | – | – |
| BGH | [9345](../codes/climate/9345.json) | – | – | – |
| Black + Decker | [3400](../codes/climate/3400.json) | – | – | – |
| Blueridge | [2220](../codes/climate/2220.json) | – | – | – |
| Bomaker | – | [3004](../codes/media_player/3004.json) | – | – |
| Bora | [2880](../codes/climate/2880.json) | – | – | – |
| Bosch | [2740](../codes/climate/2740.json), [9302](../codes/climate/9302.json) | – | – | – |
| Bush | – | [3005](../codes/media_player/3005.json) | – | – |
| Cambridge Audio | – | [3200](../codes/media_player/3200.json), [8100](../codes/media_player/8100.json) | – | – |
| Canon | – | [3006](../codes/media_player/3006.json) | – | – |
| Carrier | [1160](../codes/climate/1160.json), [1161](../codes/climate/1161.json), [1162](../codes/climate/1162.json), [1163](../codes/climate/1163.json), [1164](../codes/climate/1164.json), [1165](../codes/climate/1165.json), [1166](../codes/climate/1166.json), [9303](../codes/climate/9303.json) | – | – | – |
| Casper | [3240](../codes/climate/3240.json), [3241](../codes/climate/3241.json) | – | – | – |
| Cecotec | [3100](../codes/climate/3100.json) | – | – | – |
| ChangHong | [3260](../codes/climate/3260.json) | – | – | – |
| Chigo | [1580](../codes/climate/1580.json), [1581](../codes/climate/1581.json), [1582](../codes/climate/1582.json), [4580](../codes/climate/4580.json), [4581](../codes/climate/4581.json) | – | – | – |
| Chunlan | [3320](../codes/climate/3320.json) | – | – | – |
| Clatronic | – | [3007](../codes/media_player/3007.json) | – | – |
| Clear Touch | – | [3008](../codes/media_player/3008.json) | – | – |
| Closunt | – | – | – | [3001](../codes/light/3001.json) |
| Consul | [1240](../codes/climate/1240.json), [1241](../codes/climate/1241.json) | – | – | – |
| Continental Edison | – | [3009](../codes/media_player/3009.json) | – | – |
| Cooper & Hunter | [3120](../codes/climate/3120.json), [8205](../codes/climate/8205.json) | – | – | – |
| Crown | – | [3010](../codes/media_player/3010.json) | – | – |
| Dahatsu | [1850](../codes/climate/1850.json) | – | – | – |
| Daikin | [1100](../codes/climate/1100.json), [1101](../codes/climate/1101.json), [1102](../codes/climate/1102.json), [1103](../codes/climate/1103.json), [1104](../codes/climate/1104.json), [1105](../codes/climate/1105.json), [1106](../codes/climate/1106.json), [1107](../codes/climate/1107.json), [1108](../codes/climate/1108.json), [1109](../codes/climate/1109.json), [1110](../codes/climate/1110.json), [1111](../codes/climate/1111.json), [1112](../codes/climate/1112.json), [1113](../codes/climate/1113.json), [1114](../codes/climate/1114.json), [1115](../codes/climate/1115.json), [1116](../codes/climate/1116.json), [1117](../codes/climate/1117.json), [1118](../codes/climate/1118.json), [1119](../codes/climate/1119.json), [3101](../codes/climate/3101.json), [3102](../codes/climate/3102.json), [3103](../codes/climate/3103.json), [4100](../codes/climate/4100.json), [5120](../codes/climate/5120.json), [5121](../codes/climate/5121.json), [5122](../codes/climate/5122.json), [5123](../codes/climate/5123.json), [5124](../codes/climate/5124.json), [5125](../codes/climate/5125.json), [5126](../codes/climate/5126.json), [5127](../codes/climate/5127.json), [7100](../codes/climate/7100.json), [9028](../codes/climate/9028.json), [9304](../codes/climate/9304.json), [9305](../codes/climate/9305.json), [9306](../codes/climate/9306.json), [9307](../codes/climate/9307.json), [9308](../codes/climate/9308.json), [9309](../codes/climate/9309.json), [9310](../codes/climate/9310.json), [9311](../codes/climate/9311.json), [9312](../codes/climate/9312.json) | – | – | – |
| Daitsu | [1760](../codes/climate/1760.json), [1761](../codes/climate/1761.json), [1762](../codes/climate/1762.json), [1763](../codes/climate/1763.json), [1764](../codes/climate/1764.json) | – | – | – |
| Danby | [3460](../codes/climate/3460.json), [9313](../codes/climate/9313.json) | – | – | – |
| DCG | – | – | [1200](../codes/fan/1200.json) | – |
| Della | [9314](../codes/climate/9314.json) | – | – | – |
| DeLonghi | [2240](../codes/climate/2240.json), [2241](../codes/climate/2241.json), [2242](../codes/climate/2242.json), [2243](../codes/climate/2243.json), [2244](../codes/climate/2244.json), [8213](../codes/climate/8213.json) | – | – | – |
| Denon | – | [1660](../codes/media_player/1660.json), [3011](../codes/media_player/3011.json), [3012](../codes/media_player/3012.json), [3013](../codes/media_player/3013.json) | – | – |
| Devanti | [3180](../codes/climate/3180.json) | – | – | – |
| Dialog | – | [1580](../codes/media_player/1580.json) | – | – |
| Dimplex | [2060](../codes/climate/2060.json) | – | – | – |
| Disney | – | [3014](../codes/media_player/3014.json) | – | – |
| DynaScan | – | [3015](../codes/media_player/3015.json) | – | – |
| ECA | [3620](../codes/climate/3620.json) | – | – | – |
| EcoAir | [2960](../codes/climate/2960.json) | – | – | – |
| Edifier | – | [1460](../codes/media_player/1460.json), [1461](../codes/media_player/1461.json), [3016](../codes/media_player/3016.json), [3017](../codes/media_player/3017.json) | – | – |
| Elco | [3520](../codes/climate/3520.json) | – | – | – |
| Electra | [1940](../codes/climate/1940.json), [1941](../codes/climate/1941.json), [1942](../codes/climate/1942.json), [1943](../codes/climate/1943.json), [1944](../codes/climate/1944.json), [1945](../codes/climate/1945.json), [1946](../codes/climate/1946.json), [1947](../codes/climate/1947.json), [1948](../codes/climate/1948.json), [9315](../codes/climate/9315.json) | – | – | – |
| Electrolux | [1700](../codes/climate/1700.json), [1701](../codes/climate/1701.json), [1702](../codes/climate/1702.json), [1703](../codes/climate/1703.json), [1704](../codes/climate/1704.json), [1705](../codes/climate/1705.json), [1706](../codes/climate/1706.json), [8203](../codes/climate/8203.json), [8204](../codes/climate/8204.json), [8207](../codes/climate/8207.json) | – | – | – |
| ELGIN | [2800](../codes/climate/2800.json), [2801](../codes/climate/2801.json) | – | – | – |
| elWron | – | [3018](../codes/media_player/3018.json) | – | – |
| Emerson | – | [3019](../codes/media_player/3019.json), [3020](../codes/media_player/3020.json) | – | – |
| Endesa | [2500](../codes/climate/2500.json) | – | – | – |
| Epson | – | [1540](../codes/media_player/1540.json), [3021](../codes/media_player/3021.json) | – | – |
| Equation | [2600](../codes/climate/2600.json) | – | – | – |
| Erisson | [1720](../codes/climate/1720.json) | – | – | – |
| Europace | – | – | [1120](../codes/fan/1120.json) | – |
| Eurotools | [3580](../codes/climate/3580.json) | – | – | – |
| Family | [7741](../codes/climate/7741.json) | – | – | – |
| FanWorld | [2460](../codes/climate/2460.json) | – | – | – |
| Fedders | [3700](../codes/climate/3700.json) | – | – | – |
| Fevislight | – | – | – | [3002](../codes/light/3002.json) |
| Fisher | [2640](../codes/climate/2640.json), [2641](../codes/climate/2641.json), [2642](../codes/climate/2642.json) | – | – | – |
| FlinQ | [3420](../codes/climate/3420.json) | – | – | – |
| Flouu | [2360](../codes/climate/2360.json) | – | – | – |
| Fosi Audio | – | [3022](../codes/media_player/3022.json), [3023](../codes/media_player/3023.json) | – | – |
| FPD | – | [3024](../codes/media_player/3024.json) | – | – |
| Friedrich | [3200](../codes/climate/3200.json), [3500](../codes/climate/3500.json) | – | – | – |
| Fuji | [1980](../codes/climate/1980.json) | – | – | – |
| FUJIKO | [1640](../codes/climate/1640.json) | – | – | – |
| Fujitsu | [1280](../codes/climate/1280.json), [1281](../codes/climate/1281.json), [1282](../codes/climate/1282.json), [1283](../codes/climate/1283.json), [1284](../codes/climate/1284.json), [1285](../codes/climate/1285.json), [1286](../codes/climate/1286.json), [1287](../codes/climate/1287.json), [1288](../codes/climate/1288.json), [1289](../codes/climate/1289.json), [1290](../codes/climate/1290.json), [1291](../codes/climate/1291.json), [1292](../codes/climate/1292.json), [1293](../codes/climate/1293.json), [1294](../codes/climate/1294.json), [1295](../codes/climate/1295.json), [1296](../codes/climate/1296.json), [1297](../codes/climate/1297.json), [1298](../codes/climate/1298.json), [1299](../codes/climate/1299.json), [4285](../codes/climate/4285.json), [6667](../codes/climate/6667.json), [6687](../codes/climate/6687.json), [7285](../codes/climate/7285.json), [7286](../codes/climate/7286.json), [7290](../codes/climate/7290.json), [8215](../codes/climate/8215.json), [8216](../codes/climate/8216.json), [9180](../codes/climate/9180.json), [9316](../codes/climate/9316.json) | – | – | – |
| Fujitsu General | [8208](../codes/climate/8208.json) | – | – | – |
| Gaimoo | – | [3025](../codes/media_player/3025.json) | – | – |
| Galanz | [2520](../codes/climate/2520.json) | – | – | – |
| Galletti | [9021](../codes/climate/9021.json) | – | – | – |
| GE | – | – | – | [3003](../codes/light/3003.json) |
| General Climate | [9317](../codes/climate/9317.json) | – | – | – |
| General Electric | [1040](../codes/climate/1040.json), [1041](../codes/climate/1041.json), [1042](../codes/climate/1042.json), [1043](../codes/climate/1043.json), [1044](../codes/climate/1044.json) | – | – | – |
| Generic | [9318](../codes/climate/9318.json) | – | – | – |
| Goodman | [2900](../codes/climate/2900.json) | – | – | – |
| Gree | [1180](../codes/climate/1180.json), [1181](../codes/climate/1181.json), [1182](../codes/climate/1182.json), [1183](../codes/climate/1183.json), [1184](../codes/climate/1184.json), [1185](../codes/climate/1185.json), [1186](../codes/climate/1186.json), [1187](../codes/climate/1187.json), [1188](../codes/climate/1188.json), [1189](../codes/climate/1189.json), [1190](../codes/climate/1190.json), [1191](../codes/climate/1191.json), [4180](../codes/climate/4180.json), [4181](../codes/climate/4181.json), [9319](../codes/climate/9319.json), [9320](../codes/climate/9320.json) | – | – | – |
| Grundig | – | [1280](../codes/media_player/1280.json) | – | – |
| Haier | [1320](../codes/climate/1320.json), [1321](../codes/climate/1321.json), [1322](../codes/climate/1322.json), [8202](../codes/climate/8202.json) | – | – | – |
| Hantech | [2280](../codes/climate/2280.json), [2281](../codes/climate/2281.json) | – | – | – |
| HappyTree | [3060](../codes/climate/3060.json) | – | – | – |
| Harbor Breeze | – | – | [1080](../codes/fan/1080.json), [1081](../codes/fan/1081.json) | – |
| Harman Kardon | – | [3026](../codes/media_player/3026.json) | – | – |
| Hermann Saunier Duval | [1881](../codes/climate/1881.json) | – | – | – |
| Hisense | [1520](../codes/climate/1520.json), [1521](../codes/climate/1521.json), [1522](../codes/climate/1522.json), [1523](../codes/climate/1523.json), [1524](../codes/climate/1524.json), [5520](../codes/climate/5520.json), [7523](../codes/climate/7523.json), [9321](../codes/climate/9321.json), [9322](../codes/climate/9322.json), [9323](../codes/climate/9323.json) | [3201](../codes/media_player/3201.json) | – | – |
| Hitachi | [1080](../codes/climate/1080.json), [1081](../codes/climate/1081.json), [1082](../codes/climate/1082.json), [1084](../codes/climate/1084.json), [1085](../codes/climate/1085.json), [1086](../codes/climate/1086.json), [1087](../codes/climate/1087.json), [1088](../codes/climate/1088.json), [1089](../codes/climate/1089.json), [1090](../codes/climate/1090.json), [1091](../codes/climate/1091.json), [1092](../codes/climate/1092.json), [1093](../codes/climate/1093.json), [9324](../codes/climate/9324.json), [9325](../codes/climate/9325.json) | [3027](../codes/media_player/3027.json) | – | – |
| HLKZine | – | – | – | [3004](../codes/light/3004.json) |
| Hokkaido | [2180](../codes/climate/2180.json) | – | – | – |
| Hommer | [3480](../codes/climate/3480.json) | – | – | – |
| HTW | [2840](../codes/climate/2840.json) | – | – | – |
| Hualing | [1840](../codes/climate/1840.json) | – | – | – |
| Hwarin | [9326](../codes/climate/9326.json), [9327](../codes/climate/9327.json) | – | – | – |
| Hyundai | [2660](../codes/climate/2660.json), [2661](../codes/climate/2661.json), [2662](../codes/climate/2662.json), [2663](../codes/climate/2663.json), [2664](../codes/climate/2664.json) | – | [1260](../codes/fan/1260.json) | – |
| i-CAN | – | [1600](../codes/media_player/1600.json) | – | – |
| i3-Technologies | – | [3028](../codes/media_player/3028.json) | – | – |
| IGC | [2200](../codes/climate/2200.json) | – | – | – |
| Insignia | [3001](../codes/climate/3001.json) | [1080](../codes/media_player/1080.json), [3029](../codes/media_player/3029.json) | – | – |
| Iris Ohyama | – | – | – | [1000](../codes/light/1000.json), [3005](../codes/light/3005.json), [3006](../codes/light/3006.json) |
| JBL | – | [1420](../codes/media_player/1420.json), [1421](../codes/media_player/1421.json), [3030](../codes/media_player/3030.json) | – | – |
| Junkers | [1480](../codes/climate/1480.json), [1481](../codes/climate/1481.json) | – | – | – |
| JVC | – | [1520](../codes/media_player/1520.json), [3031](../codes/media_player/3031.json), [3032](../codes/media_player/3032.json) | – | – |
| Kaden | [3360](../codes/climate/3360.json) | – | – | – |
| Kaleidescape | – | [3033](../codes/media_player/3033.json) | – | – |
| Kanto | – | [1480](../codes/media_player/1480.json), [3034](../codes/media_player/3034.json) | – | – |
| Kaysun | [3680](../codes/climate/3680.json) | – | – | – |
| Kaze | – | – | [1000](../codes/fan/1000.json) | – |
| KDK | – | – | [1400](../codes/fan/1400.json), [3200](../codes/fan/3200.json) | – |
| Kelvinator | [1740](../codes/climate/1740.json), [1741](../codes/climate/1741.json), [7740](../codes/climate/7740.json) | – | – | – |
| Kendal | – | – | [1300](../codes/fan/1300.json) | – |
| Kenwood | – | [3202](../codes/media_player/3202.json) | – | – |
| Kivi | – | [8208](../codes/media_player/8208.json) | – | – |
| Klasse | [3020](../codes/climate/3020.json) | – | – | – |
| Kmouk | – | [3035](../codes/media_player/3035.json) | – | – |
| Kogan | – | [3036](../codes/media_player/3036.json) | – | – |
| Kolin | [2700](../codes/climate/2700.json), [8700](../codes/climate/8700.json) | – | – | – |
| Komeco | [2620](../codes/climate/2620.json) | – | – | – |
| KOREL | [2580](../codes/climate/2580.json) | – | – | – |
| Korichi | – | – | [3201](../codes/fan/3201.json) | – |
| Lennox | [2160](../codes/climate/2160.json), [2161](../codes/climate/2161.json), [2162](../codes/climate/2162.json) | – | – | – |
| LG | [1060](../codes/climate/1060.json), [1061](../codes/climate/1061.json), [1062](../codes/climate/1062.json), [1063](../codes/climate/1063.json), [1064](../codes/climate/1064.json), [1065](../codes/climate/1065.json), [1066](../codes/climate/1066.json), [1067](../codes/climate/1067.json), [1068](../codes/climate/1068.json), [1069](../codes/climate/1069.json), [1070](../codes/climate/1070.json), [1071](../codes/climate/1071.json), [1083](../codes/climate/1083.json), [4060](../codes/climate/4060.json), [7062](../codes/climate/7062.json), [7065](../codes/climate/7065.json), [9328](../codes/climate/9328.json) | [1040](../codes/media_player/1040.json), [1041](../codes/media_player/1041.json), [1042](../codes/media_player/1042.json), [1043](../codes/media_player/1043.json), [3037](../codes/media_player/3037.json) | – | – |
| Livarno | – | – | – | [3007](../codes/light/3007.json) |
| Logitech | – | [1160](../codes/media_player/1160.json), [1161](../codes/media_player/1161.json), [1162](../codes/media_player/1162.json), [3203](../codes/media_player/3203.json) | – | – |
| Lucci Air | – | – | [1040](../codes/fan/1040.json), [1041](../codes/fan/1041.json), [7040](../codes/fan/7040.json) | – |
| MAG | – | [3038](../codes/media_player/3038.json) | – | – |
| Magnavox | – | [3039](../codes/media_player/3039.json) | – | – |
| Mallory | – | – | [1240](../codes/fan/1240.json) | – |
| Manhattan | – | [3040](../codes/media_player/3040.json) | – | – |
| Marantz | – | [3041](../codes/media_player/3041.json), [3042](../codes/media_player/3042.json), [3043](../codes/media_player/3043.json) | – | – |
| Matchless | – | – | – | [3008](../codes/light/3008.json) |
| MAXE | [9329](../codes/climate/9329.json), [9330](../codes/climate/9330.json) | – | – | – |
| Microlab | – | [3044](../codes/media_player/3044.json) | – | – |
| Midea | [1380](../codes/climate/1380.json), [1381](../codes/climate/1381.json), [1382](../codes/climate/1382.json), [1383](../codes/climate/1383.json), [1384](../codes/climate/1384.json), [1385](../codes/climate/1385.json), [1386](../codes/climate/1386.json), [1387](../codes/climate/1387.json), [1388](../codes/climate/1388.json), [1389](../codes/climate/1389.json), [1390](../codes/climate/1390.json), [1391](../codes/climate/1391.json), [1392](../codes/climate/1392.json), [1393](../codes/climate/1393.json), [1394](../codes/climate/1394.json), [1395](../codes/climate/1395.json), [1396](../codes/climate/1396.json), [1397](../codes/climate/1397.json), [1832](../codes/climate/1832.json), [4380](../codes/climate/4380.json), [4381](../codes/climate/4381.json), [7386](../codes/climate/7386.json), [8211](../codes/climate/8211.json) | – | – | – |
| Mirage | [2100](../codes/climate/2100.json) | – | – | – |
| Mistral | [2560](../codes/climate/2560.json) | – | – | – |
| Mitsubishi | [1122](../codes/climate/1122.json), [1124](../codes/climate/1124.json), [1135](../codes/climate/1135.json), [1139](../codes/climate/1139.json), [7124](../codes/climate/7124.json) | – | [1220](../codes/fan/1220.json) | – |
| Mitsubishi Electric | [1120](../codes/climate/1120.json), [1121](../codes/climate/1121.json), [1123](../codes/climate/1123.json), [1125](../codes/climate/1125.json), [1126](../codes/climate/1126.json), [1127](../codes/climate/1127.json), [1128](../codes/climate/1128.json), [1129](../codes/climate/1129.json), [1130](../codes/climate/1130.json), [1131](../codes/climate/1131.json), [1132](../codes/climate/1132.json), [1134](../codes/climate/1134.json), [1136](../codes/climate/1136.json), [1137](../codes/climate/1137.json), [1138](../codes/climate/1138.json), [1141](../codes/climate/1141.json), [1142](../codes/climate/1142.json), [1143](../codes/climate/1143.json), [4124](../codes/climate/4124.json), [4129](../codes/climate/4129.json), [5140](../codes/climate/5140.json), [6668](../codes/climate/6668.json), [8200](../codes/climate/8200.json), [8201](../codes/climate/8201.json), [8209](../codes/climate/8209.json), [8210](../codes/climate/8210.json), [8214](../codes/climate/8214.json), [9331](../codes/climate/9331.json), [9332](../codes/climate/9332.json), [9333](../codes/climate/9333.json), [9334](../codes/climate/9334.json) | – | – | – |
| Mitsubishi Electric Starmex | [1133](../codes/climate/1133.json) | – | – | – |
| Mitsubishi Heavy | [1680](../codes/climate/1680.json), [1681](../codes/climate/1681.json), [1682](../codes/climate/1682.json), [1683](../codes/climate/1683.json), [1685](../codes/climate/1685.json), [1686](../codes/climate/1686.json), [1687](../codes/climate/1687.json), [1688](../codes/climate/1688.json), [1689](../codes/climate/1689.json), [1690](../codes/climate/1690.json), [1691](../codes/climate/1691.json), [1692](../codes/climate/1692.json), [1693](../codes/climate/1693.json), [6686](../codes/climate/6686.json) | – | – | – |
| Mitsubishi Heavy Industries | [1684](../codes/climate/1684.json) | – | – | – |
| Montgomery Ward | – | [3045](../codes/media_player/3045.json) | – | – |
| Moredig | – | – | – | [3009](../codes/light/3009.json) |
| Movistar | – | [3204](../codes/media_player/3204.json) | – | – |
| Mundoclima | [3220](../codes/climate/3220.json) | – | – | – |
| Mystery | [3540](../codes/climate/3540.json) | – | – | – |
| Nakamichi | – | [3046](../codes/media_player/3046.json) | – | – |
| NEC | – | [3047](../codes/media_player/3047.json) | – | [1020](../codes/light/1020.json), [1021](../codes/light/1021.json) |
| Newline | – | [3048](../codes/media_player/3048.json) | – | – |
| Noblex | [9344](../codes/climate/9344.json) | [1640](../codes/media_player/1640.json) | – | – |
| Noma | – | – | – | [3010](../codes/light/3010.json) |
| OKI | – | [1300](../codes/media_player/1300.json) | – | – |
| Olimpia Splendid | [3640](../codes/climate/3640.json), [3641](../codes/climate/3641.json) | – | – | – |
| Onkyo | – | [1500](../codes/media_player/1500.json) | – | – |
| OPTOMA | – | [1360](../codes/media_player/1360.json) | – | – |
| Orient | – | – | [3202](../codes/fan/3202.json) | – |
| Pace | – | [1200](../codes/media_player/1200.json) | – | – |
| Pacific | – | – | [1100](../codes/fan/1100.json) | – |
| Panasonic | [1020](../codes/climate/1020.json), [1021](../codes/climate/1021.json), [1022](../codes/climate/1022.json), [1023](../codes/climate/1023.json), [1024](../codes/climate/1024.json), [1025](../codes/climate/1025.json), [1026](../codes/climate/1026.json), [1027](../codes/climate/1027.json), [1028](../codes/climate/1028.json), [1029](../codes/climate/1029.json), [1030](../codes/climate/1030.json), [1031](../codes/climate/1031.json), [1032](../codes/climate/1032.json), [1033](../codes/climate/1033.json), [1034](../codes/climate/1034.json), [1035](../codes/climate/1035.json), [1036](../codes/climate/1036.json), [7032](../codes/climate/7032.json), [9335](../codes/climate/9335.json), [9336](../codes/climate/9336.json) | [3049](../codes/media_player/3049.json), [3050](../codes/media_player/3050.json) | [3203](../codes/fan/3203.json) | – |
| PARKAIR | [3300](../codes/climate/3300.json) | – | – | – |
| Pearl | [2820](../codes/climate/2820.json) | – | – | – |
| Philco | [3000](../codes/climate/3000.json) | – | – | – |
| Philips | – | [1000](../codes/media_player/1000.json), [1001](../codes/media_player/1001.json), [1002](../codes/media_player/1002.json), [1003](../codes/media_player/1003.json), [3051](../codes/media_player/3051.json), [3052](../codes/media_player/3052.json), [3053](../codes/media_player/3053.json), [3054](../codes/media_player/3054.json), [3055](../codes/media_player/3055.json), [3056](../codes/media_player/3056.json) | – | – |
| Pioneer | [2040](../codes/climate/2040.json), [2041](../codes/climate/2041.json) | [1400](../codes/media_player/1400.json), [3057](../codes/media_player/3057.json), [3058](../codes/media_player/3058.json), [3059](../codes/media_player/3059.json), [3060](../codes/media_player/3060.json), [3205](../codes/media_player/3205.json) | – | – |
| Planar | – | [3061](../codes/media_player/3061.json) | – | – |
| Polk Audio | – | [3062](../codes/media_player/3062.json) | – | – |
| Profio | [2260](../codes/climate/2260.json) | – | – | – |
| Promethean | – | [3063](../codes/media_player/3063.json) | – | – |
| Putrims | – | [3064](../codes/media_player/3064.json) | – | – |
| QNAP | – | [3065](../codes/media_player/3065.json) | – | – |
| Riello | [1820](../codes/climate/1820.json), [3600](../codes/climate/3600.json) | – | – | – |
| RME | – | [1140](../codes/media_player/1140.json) | – | – |
| Roberts | – | [3066](../codes/media_player/3066.json) | – | – |
| Rotenso | [2480](../codes/climate/2480.json) | – | – | – |
| ROYAL | [1660](../codes/climate/1660.json), [1661](../codes/climate/1661.json) | – | – | – |
| SAGA | [2940](../codes/climate/2940.json) | – | – | – |
| Samsung | [1400](../codes/climate/1400.json), [1401](../codes/climate/1401.json), [1402](../codes/climate/1402.json), [1403](../codes/climate/1403.json), [1404](../codes/climate/1404.json), [1405](../codes/climate/1405.json), [1406](../codes/climate/1406.json), [1407](../codes/climate/1407.json), [1408](../codes/climate/1408.json), [1409](../codes/climate/1409.json), [1410](../codes/climate/1410.json), [1411](../codes/climate/1411.json), [1412](../codes/climate/1412.json), [1413](../codes/climate/1413.json), [9337](../codes/climate/9337.json), [9338](../codes/climate/9338.json) | [1060](../codes/media_player/1060.json), [1061](../codes/media_player/1061.json), [1062](../codes/media_player/1062.json), [1063](../codes/media_player/1063.json), [1064](../codes/media_player/1064.json), [1065](../codes/media_player/1065.json), [1066](../codes/media_player/1066.json), [3067](../codes/media_player/3067.json), [3068](../codes/media_player/3068.json), [7060](../codes/media_player/7060.json) | – | – |
| Sanyo | [1500](../codes/climate/1500.json), [1501](../codes/climate/1501.json), [1502](../codes/climate/1502.json), [9339](../codes/climate/9339.json), [9340](../codes/climate/9340.json) | [3069](../codes/media_player/3069.json) | – | – |
| Saunier Duval | [1880](../codes/climate/1880.json) | – | – | – |
| SEG | – | [3070](../codes/media_player/3070.json) | – | – |
| Sendo | [2080](../codes/climate/2080.json) | – | – | – |
| Senville | [2860](../codes/climate/2860.json), [2861](../codes/climate/2861.json) | – | – | – |
| Sharp | [1300](../codes/climate/1300.json), [1301](../codes/climate/1301.json), [1302](../codes/climate/1302.json), [7300](../codes/climate/7300.json) | [1620](../codes/media_player/1620.json) | – | – |
| Shinwoo | [9341](../codes/climate/9341.json) | – | – | – |
| Sibrille | – | – | – | [3011](../codes/light/3011.json) |
| Sigma | [3280](../codes/climate/3280.json) | – | – | – |
| Silver | – | [1220](../codes/media_player/1220.json) | – | – |
| Silvercrest | [8206](../codes/climate/8206.json) | – | – | [1080](../codes/light/1080.json) |
| Simbio | [1860](../codes/climate/1860.json) | – | – | – |
| Sintech | [1420](../codes/climate/1420.json) | – | – | – |
| Sky | – | [1320](../codes/media_player/1320.json) | – | – |
| SMC | – | – | [1140](../codes/fan/1140.json) | – |
| SMSL | – | [3206](../codes/media_player/3206.json) | – | – |
| Sony | – | [1020](../codes/media_player/1020.json), [3071](../codes/media_player/3071.json), [3072](../codes/media_player/3072.json), [3073](../codes/media_player/3073.json), [3074](../codes/media_player/3074.json), [3075](../codes/media_player/3075.json), [3076](../codes/media_player/3076.json), [3077](../codes/media_player/3077.json), [7020](../codes/media_player/7020.json) | – | – |
| Springer | [1360](../codes/climate/1360.json) | – | – | – |
| Starwind | – | [3078](../codes/media_player/3078.json) | – | – |
| Sungold | [1220](../codes/climate/1220.json) | – | – | – |
| Super Fan | – | – | [1060](../codes/fan/1060.json) | – |
| Tadiran | [1340](../codes/climate/1340.json), [1341](../codes/climate/1341.json), [1342](../codes/climate/1342.json), [1343](../codes/climate/1343.json), [1344](../codes/climate/1344.json), [1345](../codes/climate/1345.json), [1346](../codes/climate/1346.json), [1347](../codes/climate/1347.json), [1560](../codes/climate/1560.json) | – | – | – |
| Takizumi | – | – | – | [1060](../codes/light/1060.json) |
| Taobao | – | – | [1280](../codes/fan/1280.json) | [1100](../codes/light/1100.json) |
| TCL | [1900](../codes/climate/1900.json), [1901](../codes/climate/1901.json), [1902](../codes/climate/1902.json) | [1180](../codes/media_player/1180.json), [1181](../codes/media_player/1181.json), [1182](../codes/media_player/1182.json), [3207](../codes/media_player/3207.json) | – | – |
| Teac | – | [3079](../codes/media_player/3079.json), [3080](../codes/media_player/3080.json) | – | – |
| Technibel | [2120](../codes/climate/2120.json) | – | – | – |
| Technika | – | [3081](../codes/media_player/3081.json) | – | – |
| TechnoLux | [4800](../codes/climate/4800.json) | – | – | – |
| Teco | [3660](../codes/climate/3660.json) | – | – | – |
| Tesla | – | [3082](../codes/media_player/3082.json) | – | – |
| Teufel | – | [3083](../codes/media_player/3083.json) | – | – |
| Tevion | – | [3084](../codes/media_player/3084.json) | – | – |
| Thomson | – | [1260](../codes/media_player/1260.json) | – | – |
| Thonet & Vander | – | [3085](../codes/media_player/3085.json) | – | – |
| ThreeSixty Fans | – | – | [1320](../codes/fan/1320.json) | – |
| Thunrlge | – | [3086](../codes/media_player/3086.json) | – | – |
| Top House | – | [1680](../codes/media_player/1680.json) | – | – |
| Toptro | – | [3087](../codes/media_player/3087.json) | – | – |
| Tornado | [1620](../codes/climate/1620.json), [1621](../codes/climate/1621.json), [1622](../codes/climate/1622.json), [1623](../codes/climate/1623.json), [1624](../codes/climate/1624.json), [1625](../codes/climate/1625.json), [1626](../codes/climate/1626.json), [1627](../codes/climate/1627.json), [9342](../codes/climate/9342.json) | – | – | – |
| Toshiba | [1260](../codes/climate/1260.json), [1261](../codes/climate/1261.json), [1262](../codes/climate/1262.json), [1263](../codes/climate/1263.json), [1264](../codes/climate/1264.json), [1265](../codes/climate/1265.json), [1266](../codes/climate/1266.json), [7260](../codes/climate/7260.json), [9260](../codes/climate/9260.json), [9343](../codes/climate/9343.json) | [1100](../codes/media_player/1100.json), [3088](../codes/media_player/3088.json), [3089](../codes/media_player/3089.json) | – | [1040](../codes/light/1040.json) |
| Tosot | [1200](../codes/climate/1200.json) | – | – | – |
| Totalplay | – | [3208](../codes/media_player/3208.json) | – | – |
| Toyotomi | [1000](../codes/climate/1000.json), [1001](../codes/climate/1001.json), [1002](../codes/climate/1002.json) | – | – | – |
| Trane | [3560](../codes/climate/3560.json), [8701](../codes/climate/8701.json) | – | – | – |
| Tristar | [2760](../codes/climate/2760.json) | – | – | – |
| Trotec | [1780](../codes/climate/1780.json), [1781](../codes/climate/1781.json), [1782](../codes/climate/1782.json), [1783](../codes/climate/1783.json) | – | – | – |
| TurboX | – | [1240](../codes/media_player/1240.json) | – | – |
| TV89 | – | [3090](../codes/media_player/3090.json) | – | – |
| Tween Light | – | – | – | [3012](../codes/light/3012.json) |
| Ultimea | – | [3091](../codes/media_player/3091.json), [3092](../codes/media_player/3092.json) | – | – |
| Unionaire | [2140](../codes/climate/2140.json) | – | – | – |
| Vaillant | [2440](../codes/climate/2440.json), [6666](../codes/climate/6666.json) | – | – | – |
| Viessmann | [3040](../codes/climate/3040.json) | – | – | – |
| Viomi | [8720](../codes/climate/8720.json) | – | – | – |
| Vizio | – | [3093](../codes/media_player/3093.json), [3094](../codes/media_player/3094.json) | – | – |
| Voltas | [3080](../codes/climate/3080.json) | – | – | – |
| Vortex | [2340](../codes/climate/2340.json) | – | – | – |
| VS | [2420](../codes/climate/2420.json) | – | – | – |
| Wanbo | – | [3095](../codes/media_player/3095.json) | – | – |
| Westinghouse | – | – | [8207](../codes/fan/8207.json) | [1120](../codes/light/1120.json) |
| Whirlpool | [1540](../codes/climate/1540.json), [1542](../codes/climate/1542.json), [1543](../codes/climate/1543.json) | – | – | – |
| Whynter | [2320](../codes/climate/2320.json), [2321](../codes/climate/2321.json), [2322](../codes/climate/2322.json) | – | – | – |
| Wide | [3340](../codes/climate/3340.json) | – | – | – |
| Winia | [3440](../codes/climate/3440.json) | – | – | – |
| Xiaomi | [2780](../codes/climate/2780.json) | [1380](../codes/media_player/1380.json) | – | – |
| Xoro | – | [3096](../codes/media_player/3096.json) | – | – |
| Yaber | – | [3097](../codes/media_player/3097.json), [3098](../codes/media_player/3098.json) | – | – |
| Yamaha | – | [1120](../codes/media_player/1120.json), [1121](../codes/media_player/1121.json), [1122](../codes/media_player/1122.json), [1123](../codes/media_player/1123.json), [1124](../codes/media_player/1124.json), [3099](../codes/media_player/3099.json), [3100](../codes/media_player/3100.json), [9999](../codes/media_player/9999.json) | – | – |
| Yamato | [7401](../codes/climate/7401.json) | – | – | – |
| Yamatsu | [2400](../codes/climate/2400.json) | – | – | – |
| Yoton | – | [3101](../codes/media_player/3101.json) | – | – |
| Zanussi | [2300](../codes/climate/2300.json), [2301](../codes/climate/2301.json) | – | – | – |
| Zephir | [3380](../codes/climate/3380.json) | – | – | – |
| ZTE | – | [7460](../codes/media_player/7460.json) | – | – |

## Where the files come from

| Origin | Files | What they are |
|---|---|---|
| SmartIR | 544 | The two previous projects, with the work of their whole community |
| [Flipper-IRDB](https://github.com/Lucaslhm/Flipper-IRDB) | 115 | Remotes published under CC0, converted. Checked on a computer, not on the devices |
| [Copies of SmartIR](COMMUNITY_SOURCES.md) | 57 | Files that people had in their own copies of SmartIR. Checked on a computer, not on the devices by us |
| Pull requests of SmartIR | 17 | Contributed there and not merged yet. See [UPSTREAM_SYNC.md](UPSTREAM_SYNC.md) |
| [Generated](../README.md#air-conditioners-from-a-protocol) | 2 | Made from the description of the protocol, without captures. Not tried on the devices |
| This project | 2 | Captured from our own equipment |
