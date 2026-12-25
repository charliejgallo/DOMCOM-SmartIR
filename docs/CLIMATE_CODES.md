## Available codes for Climate devices

The following are the code files created by the amazing people in the community. Before you start creating your own code file, try if one of them works for your device. **Please clone this repo and open Pull Request to include your own working and not included codes in the supported models.** Contributing to your own code files is most welcome.

Files 9300 to 9343 come from [copies of SmartIR](COMMUNITY_SOURCES.md) and were checked on a computer, but not on the devices by us.

Files 9344 (Noblex) and 9345 (BGH, Hisense and Tadiran units sold in Argentina that work with the BGH Smart Control HPA-4911) were not captured: `tools/generate_climate.py` made them from the description of their protocols. They were checked on a computer, but not on the devices by us.

In 9345 the same signal turns the unit on and off, so Home Assistant has to know which one it is. If the unit was turned on or off with its own remote, they get out of step and the button does the opposite: turn it on or off once with the remote to fix it, or set a power sensor to avoid it.

<!-- Written by tools/build_code_tables.py: do not edit the table by hand. -->

| Number | Brand | Models | Protocol | Modes | Temperature | Fan speeds | Swing | Origin |
|---|---|---|---|---|---|---|---|---|
| [1140](../codes/climate/1140.json) | Actron | Unknown | Coolix | cool, heat | 17–30 °C | 4 | – | SmartIR |
| [2720](../codes/climate/2720.json) | AEG | AXP35U538CW | Electra / AUX | cool, dry, fan, auto | 16–32 °C | 4 | – | SmartIR |
| [9300](../codes/climate/9300.json) | AEG | AXP26U338BW | Electra / AUX | cool, dry, fan | 16–32 °C | 4 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [2000](../codes/climate/2000.json) | Aeronik | ASO-12IL, ASI-12IL | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [2980](../codes/climate/2980.json) | Agratto | ECST12FR4-02, ECST19QFIR4-02 | TCL 112 | cool, heat, auto | 16–31 °C | 1 | – | SmartIR |
| [9301](../codes/climate/9301.json) | AirNova | Unknown | Not identified (30 bits) | cool, heat | 15–30 °C | 1 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1440](../codes/climate/1440.json) | Akai | Unknown | Not identified (96 bits) | cool, heat, dry, fan, auto | 16–32 °C | 4 | – | SmartIR |
| [1441](../codes/climate/1441.json) | Akai | TEM-26CHSAAK5, TEM-70CHSAAK5, TEM-26CHSAKA5, TEM-35CHSAKA, TEM-50CHSAKA, TEM-35CHSABH, TEM-35CHSF | TCL 112 / Mitsubishi 112 | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [1460](../codes/climate/1460.json) | Alliance | Unknown | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 3 | – | SmartIR |
| [1920](../codes/climate/1920.json) | Aokesi | Unknown | Electra / AUX | cool, heat, auto | 18–30 °C | 3 | – | SmartIR |
| [2680](../codes/climate/2680.json) | Apton | AFC-100T | Coolix | cool, dry | 17–30 °C | 4 | – | SmartIR |
| [3160](../codes/climate/3160.json) | AquaThermal | LM AURI-12 | Airton | cool, heat, dry, fan | 16–31 °C | 5 | – | SmartIR |
| [3140](../codes/climate/3140.json) | Argo | Ulisse13 | Not identified (90 bits) | cool, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [2020](../codes/climate/2020.json) | Ariston | A-IFWHxx-IGX | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1960](../codes/climate/1960.json) | AUX | Unknown | Electra / AUX | cool, heat, auto | 18–30 °C | 3 | – | SmartIR |
| [1961](../codes/climate/1961.json) | AUX | AUX FREEDOM AUX-09FH | Electra / AUX | cool, heat, dry, fan, auto | 16–32 °C | 6 | – | SmartIR |
| [1962](../codes/climate/1962.json) | AUX | iClima ICI-09A | Electra / AUX | cool, heat, dry, fan, auto | 16–32 °C | 5 | – | SmartIR |
| [1963](../codes/climate/1963.json) | AUX | Kendal Split Inverter | Electra / AUX | cool, heat, dry, fan, auto | 16–32 °C | 6 | – | SmartIR |
| [1964](../codes/climate/1964.json) | AUX | HMASW-H09A4 | Electra / AUX | cool, heat, dry | 18–27 °C | 3 | – | SmartIR |
| [1800](../codes/climate/1800.json) | Ballu | YKR-K/002E | Electra / AUX | cool, heat | 16–32 °C | 4 | – | SmartIR |
| [2380](../codes/climate/2380.json) | BAXI | Unknow | Electra / AUX | cool, heat, dry, fan, auto | 16–32 °C | 4 | – | SmartIR |
| [1600](../codes/climate/1600.json) | Beko | BEVCA 120 | Electra / AUX | cool, heat, dry | 16–32 °C | 3 | – | SmartIR |
| [1601](../codes/climate/1601.json) | Beko | BPAK 120 | Gree | cool, heat, dry, fan | 16–30 °C | 5 | – | SmartIR |
| [1602](../codes/climate/1602.json) | Beko | BXK 120 | TCL 112 / Mitsubishi 112 | cool, heat, dry, fan, auto | 16–31 °C | 4 | – | SmartIR |
| [1603](../codes/climate/1603.json) | Beko | BXEU 090 | Haier | cool, heat, dry | 16–30 °C | 4 | yes | SmartIR |
| [1604](../codes/climate/1604.json) | Beko | BRVPG 120 | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [8212](../codes/climate/8212.json) | Beko | BPEU 120 | Coolix | cool, heat, dry, fan | 17–30 °C | 5 | – | SmartIR |
| [2920](../codes/climate/2920.json) | Best | BSTS18CNE2 | TCL 112 | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [9345](../codes/climate/9345.json) | BGH | Smart Control HPA-4911, Hisense (Argentina), Tadiran (Argentina) | Whirlpool / Hisense | cool, heat, dry, fan, auto | 16–30 °C | 4 | yes | [Generated](../README.md#air-conditioners-from-a-protocol) |
| [3400](../codes/climate/3400.json) | Black + Decker | 810900349A, BPACT14WT | TCL 112 / Mitsubishi 112 | cool, dry, fan | 64–90 °F | 4 | yes | SmartIR |
| [2220](../codes/climate/2220.json) | Blueridge | RG57A4, BGEFU1 | Midea | cool, heat, dry, fan, auto | 62–82 °C | 5 | – | SmartIR |
| [2880](../codes/climate/2880.json) | Bora | 18SRA-HE | TCL 112 / Mitsubishi 112 | cool, dry, fan, auto | 18–30 °C | 4 | yes | SmartIR |
| [2740](../codes/climate/2740.json) | Bosch | 5000i, Midea RG10A(B2S)/BGEF (Remote) | Coolix | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [9302](../codes/climate/9302.json) | Bosch | EHP6.0AA | Sharp | cool, heat | 18–32 °C | 4 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1160](../codes/climate/1160.json) | Carrier | Unknown | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1161](../codes/climate/1161.json) | Carrier | 40GKX-024RB | Daikin 64 | cool, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [1162](../codes/climate/1162.json) | Carrier | 42TVGS024-703 | Toshiba | cool | 17–30 °C | 4 | – | SmartIR |
| [1163](../codes/climate/1163.json) | Carrier | 40MAQB12B--3, 40MAQB18B--3 | Midea | cool, heat, dry, fan, auto | 62–86 °C | 4 | – | SmartIR |
| [1164](../codes/climate/1164.json) | Carrier | 42LUVH025N-1 | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1165](../codes/climate/1165.json) | Carrier | 42P250HX, 53P250HX | Not identified (32 + 32 + 32 bits) | cool, heat, dry, fan, auto | 17–32 °C | 4 | – | SmartIR |
| [1166](../codes/climate/1166.json) | Carrier | CS-A121N | Not identified (32 + 32 + 32 bits) | cool, dry, fan | 17–32 °C | 4 | – | SmartIR |
| [9303](../codes/climate/9303.json) | Carrier | 42PQM009S | Not identified (40 bits) | cool, heat, dry, fan, auto | 17–32 °C | 4 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [3240](../codes/climate/3240.json) | Casper | SC-09FS32 | Electra / AUX | cool, heat, dry | 16–32 °C | 5 | yes | SmartIR |
| [3241](../codes/climate/3241.json) | Casper | GC-09IS35, Daikin FTKB35WMVMV | Electra / AUX | cool, heat, dry | 16–30 °C | 4 | – | SmartIR |
| [3100](../codes/climate/3100.json) | Cecotec | EnergySilence 12000 AirClima (05290) | TCL 112 | cool, heat, dry, fan | 16–30 °C | 5 | – | SmartIR |
| [3260](../codes/climate/3260.json) | ChangHong | KFR-35GW/DHR(W1-H)+2 | Xiaomi's own format | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | [Pull request](https://github.com/litinoveweedle/SmartIR/pull/189) |
| [1580](../codes/climate/1580.json) | Chigo | Unknown | Not identified (96 bits) | cool, heat, auto | 18–30 °C | 3 | – | SmartIR |
| [1581](../codes/climate/1581.json) | Chigo | ZH/TY-01 | Not identified (96 bits) | cool, heat, dry, fan, auto | 16–32 °C | 4 | – | SmartIR |
| [1582](../codes/climate/1582.json) | Chigo | ZH/TT-14 | Not identified (96 bits) | cool, heat, dry, fan | 16–32 °C | 4 | – | SmartIR |
| [4580](../codes/climate/4580.json) | Chigo | Unknown | Xiaomi's own format | cool, heat, auto | 18–30 °C | 3 | – | SmartIR |
| [4581](../codes/climate/4581.json) | Chigo | ZH/LW-03 | Xiaomi's own format | cool, heat, dry | 18–30 °C | 4 | – | SmartIR |
| [3320](../codes/climate/3320.json) | Chunlan | KFR-25GW/VW (CH-9) | Not identified (72 bits) | cool, heat, dry, fan | 15–30 °C | 4 | – | SmartIR |
| [1240](../codes/climate/1240.json) | Consul | Unknown | Not identified (56 + 56 + 56 bits) | cool, heat, auto | 18–30 °C | 3 | – | SmartIR |
| [1241](../codes/climate/1241.json) | Consul | CBV12CBBNA, CBY12DBBNA | Whirlpool / Hisense | cool, heat, dry, fan | 18–32 °C | 4 | – | SmartIR |
| [3120](../codes/climate/3120.json) | Cooper & Hunter | Unknown | Gree | cool, heat, dry, fan | 16–30 °C | 5 | yes | SmartIR |
| [8205](../codes/climate/8205.json) | Cooper & Hunter | CH-S07XN7T, CH-S09XN7T, CH-S12XN7T, CH-S18XN7T, CH-S24XN7T, CH-S30XN7T, YAP1F | Gree | cool, heat, dry, fan | 16–30 °C | 5 | yes | SmartIR |
| [1850](../codes/climate/1850.json) | Dahatsu | DMH-18 | Not identified (96 bits) | cool, heat, fan | 16–32 °C | 4 | – | [Pull request](https://github.com/litinoveweedle/SmartIR/pull/212) |
| [1100](../codes/climate/1100.json) | Daikin | FTXS25CVMB, FTXS35CVMB, FTXS60BVMB, FVXS25BVMB | Daikin | cool, heat, dry, auto | 18–30 °C | 5 | – | SmartIR |
| [1101](../codes/climate/1101.json) | Daikin | FTXS20LVMA, FTXS25LVMA, FTXS35LVMA, FTXS46LVMA, FTXS50LVMA, FTXS60LVMA, FTXS71LVMA, FTXS85LVMA, FTXS95LVMA, FVXS50FV1B, FTXL35J2V1B, FTXM25UVMA, FTXM35UVMA, FTXD25DVMA, FTXS35G2V1B, FTXM71UVMA, FTM09PV2S, FTXM35QVMA | Daikin | cool, heat, dry, fan, auto | 18–30 °C | 8 | – | SmartIR |
| [1102](../codes/climate/1102.json) | Daikin | FTV20AXV14 | Daikin 64 | cool, dry, fan | 16–30 °C | 6 | – | SmartIR |
| [1103](../codes/climate/1103.json) | Daikin | Unknown | Mitsubishi Electric | cool | 16–31 °C | 4 | – | SmartIR |
| [1104](../codes/climate/1104.json) | Daikin | TF25DVM | Daikin | cool, dry, fan | 18–32 °C | 7 | – | SmartIR |
| [1105](../codes/climate/1105.json) | Daikin | FTX12NMVJU | Daikin | cool, heat, dry, fan, auto | 64–86 °C | 9 | – | SmartIR |
| [1106](../codes/climate/1106.json) | Daikin | ATX20KV1B, ATX25KV1B, ATX35KV1B | Daikin | cool, heat, dry, fan, auto | 18–30 °C | 7 | – | SmartIR |
| [1107](../codes/climate/1107.json) | Daikin | FTX25JAV1NB | Daikin | cool, heat, dry, auto | 18–30 °C | 6 | – | SmartIR |
| [1108](../codes/climate/1108.json) | Daikin | FTXG25EV1BS, FTXG35EV1BS, FTXG35EV1BW, FTXV25WVMA | Daikin | cool, heat, dry, fan, auto | 18–32 °C | 8 | – | SmartIR |
| [1109](../codes/climate/1109.json) | Daikin | BRC4C158 | Daikin | cool, heat, dry, fan | 16–32 °C | 3 | – | SmartIR |
| [1110](../codes/climate/1110.json) | Daikin | FTC15NV14, FTC20NV14, FTC25NV14, FTC35NV14 | Daikin | cool, dry, fan | 18–32 °C | 4 | – | SmartIR |
| [1111](../codes/climate/1111.json) | Daikin | FTE09NV25 | Daikin | cool | 20–30 °C | 6 | – | SmartIR |
| [1112](../codes/climate/1112.json) | Daikin | ATKC09TV2S, FTKQ12TV2S | Daikin | cool, dry, fan | 18–32 °C | 8 | – | SmartIR |
| [1113](../codes/climate/1113.json) | Daikin | FTXV35AV1B | Gree | cool, heat, dry, fan | 16–30 °C | 5 | yes | SmartIR |
| [1114](../codes/climate/1114.json) | Daikin | FTXM35UVMZ | Daikin | cool, heat, dry, fan, auto | 18–30 °C | 8 | – | SmartIR |
| [1115](../codes/climate/1115.json) | Daikin | ftxb-c | Daikin 64 | cool, heat, dry, fan, auto | 18–32 °C | 6 | yes | SmartIR |
| [1116](../codes/climate/1116.json) | Daikin | FCQ100KAVEA | Daikin | cool, fan | 16–32 °C | 3 | yes | SmartIR |
| [1117](../codes/climate/1117.json) | Daikin | DTXF35TVMA, FTX18UVJU, FTX24UVJU | Daikin | cool, heat, dry, fan, auto | 10–32 °C | 7 | – | SmartIR |
| [1118](../codes/climate/1118.json) | Daikin | ARC452A21, FTXS09LVJU, FTXS12LVJU, FTXS15LVJU, FTXS18LVJU, FTXS24LVJU | Daikin | cool, heat | 18–26 °C | 6 | – | SmartIR |
| [1119](../codes/climate/1119.json) | Daikin | FTXS60FVMA | Daikin | cool, heat, fan | 18–24 °C | 2 | – | SmartIR |
| [3101](../codes/climate/3101.json) | Daikin | ATXS20G2V1B, ATXS25G2V1B, ATXS35G2V1B, ATXS42G2V1B, ATXS50G2V1B, FTXS20G2V1B, FTXS25G2V1B, FTXS35G2V1B, FTXS42G2V1B, FTXS50G2V1B | Daikin | cool, heat, dry, fan | 10–30 °C | 7 | – | SmartIR |
| [3102](../codes/climate/3102.json) | Daikin | FWT02GATNMV1, FWT03GATNMV1, FWT04GATNMV1, FWT05GATNMV1, FWT06GATNMV1 | Daikin 64 | cool, heat, dry, fan | 16–30 °C | 6 | yes | SmartIR |
| [3103](../codes/climate/3103.json) | Daikin | FTXS35CAVMB | Daikin | cool, heat, dry, fan, auto | 18–30 °C | 7 | yes | SmartIR |
| [4100](../codes/climate/4100.json) | Daikin | FTXS25CVMB, FTXS35CVMB, FTXS60BVMB, FVXS25BVMB | Xiaomi's own format | cool, heat, auto | 18–30 °C | 4 | – | SmartIR |
| [5120](../codes/climate/5120.json) | Daikin | ARC433B51 | Daikin | cool, heat, dry, fan, auto | 10–32 °C | 7 | yes | SmartIR |
| [5121](../codes/climate/5121.json) | Daikin | FTKQ25SAVMV | Daikin | cool, dry, fan | 18–32 °C | 7 | – | SmartIR |
| [5122](../codes/climate/5122.json) | Daikin | FWT02GATNMV1, FWT03GATNMV1, FWT04GATNMV1, FWT05GATNMV1, FWT06GATNMV1 | Daikin 64 | cool, heat, dry, fan | 16–30 °C | 5 | – | SmartIR |
| [5123](../codes/climate/5123.json) | Daikin | ATXB25C2V1B, ATXB35C2V1B, ARC470A1 | Daikin | cool, heat, dry, fan, auto | 18–32 °C | 6 | yes | SmartIR |
| [5124](../codes/climate/5124.json) | Daikin | ATKC18TV2S | Daikin | cool, dry, fan | 16–32 °C | 8 | yes | SmartIR |
| [5125](../codes/climate/5125.json) | Daikin | ARC478A51 | Daikin | cool, heat, dry, fan | 20–28 °C | 5 | – | SmartIR |
| [5126](../codes/climate/5126.json) | Daikin | FTXF20D5V1B, FTXF25D5V1B, FTXF35D5V1B, FTXF42D5V1B, FTXF50WVMA | Daikin | cool, heat, fan, auto | 15–27 °C | 5 | – | SmartIR |
| [5127](../codes/climate/5127.json) | Daikin | ATXB50CV1B, GS02 (Remote) | Daikin 64 | cool, heat, dry, fan, auto | 16–30 °C | 5 | yes | SmartIR |
| [7100](../codes/climate/7100.json) | Daikin | FWT-GT | Daikin 64 | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [9028](../codes/climate/9028.json) | Daikin | FTV28PV1L9, FTV28PV1L9-3WM-G1 | Daikin 64 | cool | 16–30 °C | 4 | – | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1619) |
| [9304](../codes/climate/9304.json) | Daikin | ARC466A41 (Remote), CTKM20RVMA, CTKM25RVM4, CTKM25RVMA, CTKM25RVMV, CTKM25VVMG, CTKM35RVM4, CTKM35RVMA, CTKM35RVMV, CTKM35VVMG, CTKM46RVMA, CTKM50VVMG, CTKP25VVMG, CTKP35VVMG, CTKP50VVMG | Daikin | cool, fan | 18–32 °C | 7 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9305](../codes/climate/9305.json) | Daikin | ARC476A2 (Remote) | Daikin | cool, heat | 14–30 °C | 7 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9306](../codes/climate/9306.json) | Daikin | ARC478A102 (Remote) | Daikin | cool, heat | 18–30 °C | 7 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9307](../codes/climate/9307.json) | Daikin | BRC4C105 (Remote) | Daikin | cool, heat | 20–30 °C | 3 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9308](../codes/climate/9308.json) | Daikin | BRC4L101 (Remote) | Daikin | cool, heat | 20–30 °C | 4 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9309](../codes/climate/9309.json) | Daikin | FT25DVM | Daikin | cool, dry, fan | 18–32 °C | 7 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9310](../codes/climate/9310.json) | Daikin | FTKQ, ARC486A52 (Remote) | Daikin | cool | 20–27 °C | 7 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9311](../codes/climate/9311.json) | Daikin | FTKZ50UV16U4, RB2CA1 (Remote) | Not identified (72 bits) | cool | 18–30 °C | 7 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9312](../codes/climate/9312.json) | Daikin | FTXS25DVMW | Daikin | cool, dry, auto | 18–32 °C | 6 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1760](../codes/climate/1760.json) | Daitsu | DS12U-RV | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1761](../codes/climate/1761.json) | Daitsu | DS-9KIDT | TCL 112 | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [1762](../codes/climate/1762.json) | Daitsu | ASD9KI-DT | TCL 112 | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [1763](../codes/climate/1763.json) | Daitsu | DOS12KIDB | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1764](../codes/climate/1764.json) | Daitsu | DS-12KIDC(WD) | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [3460](../codes/climate/3460.json) | Danby | Unknown model | Midea | cool, fan | 62–86 °F | 4 | – | SmartIR |
| [9313](../codes/climate/9313.json) | Danby | DPAC120068 | TCL 112 / Mitsubishi 112 | cool, fan, auto | 18–30 °C | 4 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9314](../codes/climate/9314.json) | Della | 014-APAC-14 | Electra / AUX | cool, heat, dry, fan, auto | 60–90 °F | 4 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [2240](../codes/climate/2240.json) | DeLonghi | PAC N82ECO, PAC AN111 | Not identified (32 bits) | cool, dry, fan | 16–32 °C | 3 | – | SmartIR |
| [2241](../codes/climate/2241.json) | DeLonghi | PAC EM77 | Electra / AUX | cool, dry, fan | 18–32 °C | 4 | – | SmartIR |
| [2242](../codes/climate/2242.json) | DeLonghi | PAC AN140HPEW | Not identified (40 bits) | cool, heat, dry, fan, auto | 13–32 °C | 5 | – | SmartIR |
| [2243](../codes/climate/2243.json) | DeLonghi | DL3000 | TCL 112 / Mitsubishi 112 | cool, heat, dry, fan, auto | 16–31 °C | 4 | – | SmartIR |
| [2244](../codes/climate/2244.json) | DeLonghi | PAC AN112 | Not identified (40 bits) | cool, dry, fan, auto | 13–32 °C | 5 | – | SmartIR |
| [8213](../codes/climate/8213.json) | DeLonghi | PAC EM93 Silent | Electra / AUX | cool, dry, fan | 18–32 °C | 5 | – | [Pull request](https://github.com/litinoveweedle/SmartIR/pull/214) |
| [3180](../codes/climate/3180.json) | Devanti | WAC-05C-WH | TCL 112 | cool, fan | 16–31 °C | 4 | yes | SmartIR |
| [2060](../codes/climate/2060.json) | Dimplex | GDPAC12RC | TCL 112 / Mitsubishi 112 | cool, heat, dry, fan | 13–32 °C | 4 | – | SmartIR |
| [3620](../codes/climate/3620.json) | ECA | ECA | TCL 112 | cool, heat, dry, fan | 16–31 °C | 3 | yes | SmartIR |
| [2960](../codes/climate/2960.json) | EcoAir | Split Type Wall Air Conditioner | Midea | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [3520](../codes/climate/3520.json) | Elco | Classic | Electra / AUX | cool, heat, dry, fan | 18–30 °C | 5 | – | SmartIR |
| [1940](../codes/climate/1940.json) | Electra | Unknown | Not identified (30 + 30 + 30 bits) | cool, heat, fan | 16–30 °C | 4 | – | SmartIR |
| [1941](../codes/climate/1941.json) | Electra | Unknown | Coolix | cool, heat, fan | 16–30 °C | 4 | – | SmartIR |
| [1942](../codes/climate/1942.json) | Electra | Electra Classic | Electra / AUX | cool, heat, fan | 16–32 °C | 4 | – | SmartIR |
| [1943](../codes/climate/1943.json) | Electra | Unknown | Coolix | cool, heat, fan | 16–30 °C | 4 | – | SmartIR |
| [1944](../codes/climate/1944.json) | Electra | Electra Platinum Plus Inverter | Coolix | cool, heat | 17–30 °C | 4 | – | SmartIR |
| [1945](../codes/climate/1945.json) | Electra | Electra | Not identified (30 + 30 + 30 bits) | cool, heat, fan | 22–27 °C | 4 | yes | SmartIR |
| [1946](../codes/climate/1946.json) | Electra | RC-3 | Not identified (29 + 29 + 29 bits) | cool, heat, fan | 16–30 °C | 4 | – | SmartIR |
| [1947](../codes/climate/1947.json) | Electra | Electra | Not identified (88 + 88 + 88 bits) | cool, heat | 10–30 °C | 3 | – | SmartIR |
| [1948](../codes/climate/1948.json) | Electra | Classic 10 | Electra / AUX | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [9315](../codes/climate/9315.json) | Electra | Unknown | Not identified (30 + 30 + 30 bits) | cool, heat | 16–30 °C | 1 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1700](../codes/climate/1700.json) | Electrolux | EACS/I-HAT/N3 | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1701](../codes/climate/1701.json) | Electrolux | EACS-HA | Gree | cool, heat, dry | 16–30 °C | 4 | – | SmartIR |
| [1702](../codes/climate/1702.json) | Electrolux | QI/QE09F, QI/QE09R, QI/QE12F, QI/QE12R, QI/QE18F, QI/QE18R, QI/QE22F, QI/QE22R, XI/XE09F, XI/XE09R, XI/XE12F, XI/XE12R, XI/XE18F, XI/XE18R, XI/XE22F, XI/XE22R | Not identified (56 + 35 + 32 bits) | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1703](../codes/climate/1703.json) | Electrolux | EXP26U758CW | Electra / AUX | cool, fan | 16–32 °C | 4 | yes | SmartIR |
| [1704](../codes/climate/1704.json) | Electrolux | EPI12LEIWI | Coolix | cool, heat, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1705](../codes/climate/1705.json) | Electrolux | EXP34U338W / YK-H/531E | Electra / AUX | cool, dry, fan, auto | 16–32 °C | 4 | yes | SmartIR |
| [1706](../codes/climate/1706.json) | Electrolux | EXP35U538CW | Electra / AUX | cool, dry, fan, auto | 16–32 °C | 4 | yes | SmartIR |
| [8203](../codes/climate/8203.json) | Electrolux | EACM-10 HR/N3 | Electra / AUX | cool, heat, dry, fan | 16–32 °C | 4 | yes | SmartIR |
| [8204](../codes/climate/8204.json) | Electrolux | EXP34U338HW | Electra / AUX | cool, heat, dry, auto | 16–32 °C | 4 | yes | SmartIR |
| [8207](../codes/climate/8207.json) | Electrolux | YAR1FB1 | Gree | cool, heat, dry, fan, auto | 16–30 °C | 8 | – | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1378) |
| [2800](../codes/climate/2800.json) | ELGIN | HVQI18B2IA | Electra / AUX | cool, heat | 16–32 °C | 1 | – | SmartIR |
| [2801](../codes/climate/2801.json) | ELGIN | HVQI12B2FB | Coolix | cool, heat | 17–30 °C | 1 | – | SmartIR |
| [2500](../codes/climate/2500.json) | Endesa | DGR11 | Whirlpool / Hisense | cool, heat, dry, fan | 18–32 °C | 6 | – | SmartIR |
| [2600](../codes/climate/2600.json) | Equation | RCH-143 | Not identified (136 bits) | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1720](../codes/climate/1720.json) | Erisson | EC-S07T2 | TCL 112 / Mitsubishi 112 | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [3580](../codes/climate/3580.json) | Eurotools | KF-25 GW/XC, KF-25GW/XC, Eurotool KF-25 GW/XC, Eurotools KF-25 GW/XC | Not identified | cool, dry, fan | 18–30 °C | 6 | yes | SmartIR |
| [7741](../codes/climate/7741.json) | Family | 12WIFI | TCL 112 | cool, heat, dry, fan | 16–31 °C | 5 | – | SmartIR |
| [2460](../codes/climate/2460.json) | FanWorld | FW6-3000 | Electra / AUX | cool, heat, dry, fan | 16–32 °C | 4 | – | SmartIR |
| [3700](../codes/climate/3700.json) | Fedders | FSF12TC1W | TCL 112 / Mitsubishi 112 | cool, heat, dry, fan, auto | 16–31 °C | 4 | yes | SmartIR |
| [2640](../codes/climate/2640.json) | Fisher | FPR-91DE4-R, FPR-121DE4-R, FPR-141DE4-R | Not identified (52 bits) | cool, heat, dry | 17–30 °C | 4 | – | SmartIR |
| [2641](../codes/climate/2641.json) | Fisher | FSOAI-SU-90AE2 | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [2642](../codes/climate/2642.json) | Fisher | FSACME-XF18CIBN | Electra / AUX | cool | 16–32 °C | 7 | – | SmartIR |
| [3420](../codes/climate/3420.json) | FlinQ | FQC8151 | Not identified (72 bits) | cool, dry, fan | 18–32 °C | 4 | – | SmartIR |
| [2360](../codes/climate/2360.json) | Flouu | Unknown | Gree | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [3200](../codes/climate/3200.json) | Friedrich | CP12G10B | LG | cool, dry, fan | 60–86 °F | 3 | – | SmartIR |
| [3500](../codes/climate/3500.json) | Friedrich | AKB73756218, AKB73756215, AKB73756214, AKB73756213, CP05G10A, CP05G10B, CP12G10B, CP15G10A, CP15G30A, CP24G30B, EP08G11A, EP08G11B, EP12G33A, EP12G33B | LG | cool, dry, fan, auto | 60–86 °F | 3 | – | SmartIR |
| [1980](../codes/climate/1980.json) | Fuji | Unknown | Fujitsu | cool, heat | 18–30 °C | 3 | – | SmartIR |
| [1640](../codes/climate/1640.json) | FUJIKO | Unknown | Haier | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1280](../codes/climate/1280.json) | Fujitsu | AR-RBE1E | Fujitsu | cool, heat, dry | 18–30 °C | 5 | – | SmartIR |
| [1281](../codes/climate/1281.json) | Fujitsu | Unknown | Fujitsu | cool, heat, dry, fan, auto | 16–29 °C | 5 | – | SmartIR |
| [1282](../codes/climate/1282.json) | Fujitsu | AR-JW11 | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1283](../codes/climate/1283.json) | Fujitsu | AR-AB5 | Not identified (64 bits) | cool, dry, fan | 18–30 °C | 4 | – | SmartIR |
| [1284](../codes/climate/1284.json) | Fujitsu | AR-REG1U | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | SmartIR |
| [1285](../codes/climate/1285.json) | Fujitsu | AR-RCE1E, AR-REG1U with AGU9RLF, AR-PZ2 | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1286](../codes/climate/1286.json) | Fujitsu | AR-JE5 | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | SmartIR |
| [1287](../codes/climate/1287.json) | Fujitsu | ASYG-LMCE, AR-REB1E, AR-REM7E, AR-REW2E, AR-REW3E | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1288](../codes/climate/1288.json) | Fujitsu | AR-AB8 | Not identified (64 bits) | cool, heat, dry, fan | 18–30 °C | 4 | – | SmartIR |
| [1289](../codes/climate/1289.json) | Fujitsu | ASYG18LF, AR-RY12, AR-REW1E, AR-REW1U | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [1290](../codes/climate/1290.json) | Fujitsu | AR-RFL7J | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1291](../codes/climate/1291.json) | Fujitsu | AR-REF1E | Fujitsu | cool, heat, dry, fan | 18–30 °C | 5 | – | SmartIR |
| [1292](../codes/climate/1292.json) | Fujitsu | ASYG18LF, AR-RY12 | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [1293](../codes/climate/1293.json) | Fujitsu | ASYG07LM, ASYG09LM, AR-REB1E | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [1294](../codes/climate/1294.json) | Fujitsu | AR-RY4 | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [1295](../codes/climate/1295.json) | Fujitsu | AR-REG1U, ASMG18CMCA | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | yes | SmartIR |
| [1296](../codes/climate/1296.json) | Fujitsu | AR-RY4 | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | SmartIR |
| [1297](../codes/climate/1297.json) | Fujitsu | AR-RY13 | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | SmartIR |
| [1298](../codes/climate/1298.json) | Fujitsu | ASTG18LVCB | Fujitsu | cool, heat, auto | 18–30 °C | 5 | – | SmartIR |
| [1299](../codes/climate/1299.json) | Fujitsu | AR-JE4 | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [4285](../codes/climate/4285.json) | Fujitsu | AR-RCE1E | Xiaomi's own format | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [6667](../codes/climate/6667.json) | Fujitsu | AR-REG1U, ASMG18CMCA | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | yes | SmartIR |
| [6687](../codes/climate/6687.json) | Fujitsu | ASYG18LF, AR-RY12 | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [7285](../codes/climate/7285.json) | Fujitsu | AR-RCE1E, AR-RCG1J (Remote) | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [7286](../codes/climate/7286.json) | Fujitsu | AR-DB1 | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1599) |
| [7290](../codes/climate/7290.json) | Fujitsu | AR-JE8 | Fujitsu | cool, heat, dry, fan | 18–30 °C | 5 | – | SmartIR |
| [8215](../codes/climate/8215.json) | Fujitsu | Unknown | Fujitsu | cool, heat, dry, fan, auto | 16–29 °C | 5 | yes | SmartIR |
| [8216](../codes/climate/8216.json) | Fujitsu | AR-REW1E | Fujitsu | cool, heat, dry, fan | 18–30 °C | 5 | – | SmartIR |
| [9180](../codes/climate/9180.json) | Fujitsu | ASTG18KMTC, ASTG22KMTC, ASTG24KMTC | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1634) |
| [9316](../codes/climate/9316.json) | Fujitsu | AR-REF3E (Remote) | Fujitsu | cool, heat, auto | 18–30 °C | 5 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [8208](../codes/climate/8208.json) | Fujitsu General | AR-AB10 | Not identified (64 bits) | cool, heat, dry, fan | 18–30 °C | 4 | – | [Pull request](https://github.com/litinoveweedle/SmartIR/pull/225) |
| [2520](../codes/climate/2520.json) | Galanz | GZ-1002B-E3 | TCL 112 / Mitsubishi 112 | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [9021](../codes/climate/9021.json) | Galletti | WI12H, AYWI12H | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 5 | – | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1629) |
| [9317](../codes/climate/9317.json) | General Climate | Unknown | Gree | cool, heat | 16–30 °C | 6 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1040](../codes/climate/1040.json) | General Electric | Unknown | Electra / AUX | cool, heat, fan | 16–32 °C | 4 | – | SmartIR |
| [1041](../codes/climate/1041.json) | General Electric | AE1PH09IWF, AE0PH09IWO, AE1PH12IWF, AE0PH12IWO, AE4PH18IWF, AE4PH18IWF, AE5PH18IWO | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1042](../codes/climate/1042.json) | General Electric | ASHA09LCC | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1043](../codes/climate/1043.json) | General Electric | ASWX09LECA | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1044](../codes/climate/1044.json) | General Electric | AHD08LXW1 | Haier | cool, dry, fan, auto | 61–86 °C | 4 | – | SmartIR |
| [9318](../codes/climate/9318.json) | Generic | DG11E1 (Remote) | Whirlpool / Hisense | cool, heat, dry, fan | 18–30 °C | 4 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [2900](../codes/climate/2900.json) | Goodman | MSH123E21AXAA, MST183E20ACAA, RG57E1/BGEU1 (remote) | Midea | cool, heat, fan | 17–30 °C | 4 | – | SmartIR |
| [1180](../codes/climate/1180.json) | Gree | GWH12-KF-K3DNA5G-I | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1181](../codes/climate/1181.json) | Gree | Unknown | Gree | cool, heat | 18–30 °C | 3 | – | SmartIR |
| [1182](../codes/climate/1182.json) | Gree | GMV-R45G/NaB-K | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1183](../codes/climate/1183.json) | Gree | Gree Smart inverter models. WiFi off. Health on. Swing modes: [swing]_[led] | Gree | cool, heat | 16–30 °C | 4 | yes | SmartIR |
| [1184](../codes/climate/1184.json) | Gree | GWH09KF, GC-EAF09HR | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1185](../codes/climate/1185.json) | Gree | KFR-50LW, YAP1F2 | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1186](../codes/climate/1186.json) | Gree | GWH18ACD-D3DNA 1M | Gree | cool, heat | 16–30 °C | 2 | – | SmartIR |
| [1187](../codes/climate/1187.json) | Gree | Unknown model | Gree | cool, heat | 16–30 °C | 2 | – | SmartIR |
| [1188](../codes/climate/1188.json) | Gree | VIR18HP230V1AH | Gree | cool, heat, dry, fan, auto | 61–86 °F | 4 | – | SmartIR |
| [1189](../codes/climate/1189.json) | Gree | Gree YAY1F1 Remote | Gree | cool, heat, dry, fan, auto | 16–30 °C | 7 | yes | SmartIR |
| [1190](../codes/climate/1190.json) | Gree | Y812A, KFR-25G, NaJ31-K | Not identified (68 bits) | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [1191](../codes/climate/1191.json) | Gree | GMV5 GMV-ND45T/A-T | Gree | cool, heat, dry | 16–30 °C | 5 | yes | SmartIR |
| [4180](../codes/climate/4180.json) | Gree | Unknown | Xiaomi's own format | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [4181](../codes/climate/4181.json) | Gree | YB1FA | Xiaomi's own format | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [9319](../codes/climate/9319.json) | Gree | YB1F2, Aeronik ASI HS5 | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9320](../codes/climate/9320.json) | Gree | YV0FB5 | Gree | cool, heat | 17–30 °C | 3 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1320](../codes/climate/1320.json) | Haier | Unknown | Haier | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1321](../codes/climate/1321.json) | Haier | Top-Tech 14 | Haier | cool, heat, dry | 16–30 °C | 4 | – | SmartIR |
| [1322](../codes/climate/1322.json) | Haier | HSU-09HPL03/R03 | Haier 176 | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [8202](../codes/climate/8202.json) | Haier | HSU12Xc7-W, 2XC7-G | Haier | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [2280](../codes/climate/2280.json) | Hantech | A018-12KR2 | Not identified (56 bits) | cool, dry, fan | 16–25 °C | 3 | – | SmartIR |
| [2281](../codes/climate/2281.json) | Hantech | A016-09KR2/A | Not identified (56 bits) | cool, dry, fan | 16–31 °C | 2 | – | SmartIR |
| [3060](../codes/climate/3060.json) | HappyTree | TAC-12CHSD/XA81 | TCL 112 | cool, heat, dry | 16–31 °C | 5 | – | SmartIR |
| [1881](../codes/climate/1881.json) | Hermann Saunier Duval | Genia Fan | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1520](../codes/climate/1520.json) | Hisense | Unknown | Fujitsu | cool, heat, dry, fan, auto | 18–30 °C | 4 | – | SmartIR |
| [1521](../codes/climate/1521.json) | Hisense | Unknown | Whirlpool / Hisense | cool, heat | 18–32 °C | 4 | – | SmartIR |
| [1522](../codes/climate/1522.json) | Hisense | DGR11R2, DC35YD01G, DG11L1-12 | Whirlpool / Hisense | cool, heat, dry, fan | 16–30 °C | 6 | – | SmartIR |
| [1523](../codes/climate/1523.json) | Hisense | RCH-RZY1-0 | Whirlpool / Hisense | cool, heat, dry, fan | 16–30 °C | 6 | – | SmartIR |
| [1524](../codes/climate/1524.json) | Hisense | DG11J1-99 | Whirlpool / Hisense | cool, heat, dry, fan | 61–86 °F | 4 | – | SmartIR |
| [5520](../codes/climate/5520.json) | Hisense | AS-07UR4SYDD815G | Whirlpool / Hisense | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [7523](../codes/climate/7523.json) | Hisense | DGR11R2 | Whirlpool / Hisense | cool, heat, dry, fan | 16–30 °C | 6 | – | SmartIR |
| [9321](../codes/climate/9321.json) | Hisense | Apple Pie Mini | Whirlpool / Hisense | cool, heat, dry | 16–30 °C | 4 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9322](../codes/climate/9322.json) | Hisense | DH AS-12UR4SYDDH | Whirlpool / Hisense | cool, heat, dry, fan | 16–30 °C | 6 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9323](../codes/climate/9323.json) | Hisense | HAC18JDN | Whirlpool / Hisense | cool, dry, fan, auto | 18–30 °C | 4 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1080](../codes/climate/1080.json) | Hitachi | RAC-50HK1 | Hitachi | cool, heat, dry | 16–30 °C | 3 | – | SmartIR |
| [1081](../codes/climate/1081.json) | Hitachi | RAC-10EH1, RAC-18EH1, RAS-10EH1, RAS-10EH3, RAS-18EH1 | Hitachi | cool, heat | 16–32 °C | 4 | – | SmartIR |
| [1082](../codes/climate/1082.json) | Hitachi | RAS-25YHA, RAS-35YHA | Hitachi | cool, heat, dry, fan | 16–32 °C | 5 | – | SmartIR |
| [1084](../codes/climate/1084.json) | Hitachi | RAS-DX18HDK, RAK-35RPC | Hitachi | cool, heat, dry, fan, auto | 16–32 °C | 5 | – | SmartIR |
| [1085](../codes/climate/1085.json) | Hitachi | RPA24B3BL | TCL 112 / Mitsubishi 112 | cool | 18–30 °C | 3 | – | SmartIR |
| [1086](../codes/climate/1086.json) | Hitachi | RAC-28NK1, RAC-36NK1 | Hitachi | cool, heat, dry | 16–32 °C | 3 | – | SmartIR |
| [1087](../codes/climate/1087.json) | Hitachi | RAS-E25YHAB, RAS-E35YHAB, RAS-E50YHAB | Not identified | cool, heat, dry, fan, auto | 16–32 °C | 5 | – | SmartIR |
| [1088](../codes/climate/1088.json) | Hitachi | RAF-25REX, RAF-35REX, RAF-50REX | Hitachi | cool, heat, dry, fan, auto | 16–32 °C | 5 | – | SmartIR |
| [1089](../codes/climate/1089.json) | Hitachi | RAK-35RXE | Hitachi | cool, heat, dry, fan, auto | 16–32 °C | 5 | – | SmartIR |
| [1090](../codes/climate/1090.json) | Hitachi | RAK-50RPE | Hitachi | cool, heat, dry, fan, auto | 16–32 °C | 5 | yes | SmartIR |
| [1091](../codes/climate/1091.json) | Hitachi | HSPE2700FCINV, HSPE3200FCINV, HSPE5400FCINV, HSPE6400FCINV | Whirlpool / Hisense | cool, heat, dry, fan, auto | 16–30 °C | 6 | – | SmartIR |
| [1092](../codes/climate/1092.json) | Hitachi | RAS-E14HB | Hitachi | cool, heat, dry | 16–32 °C | 5 | – | SmartIR |
| [1093](../codes/climate/1093.json) | Hitachi | RMC324EAD | Not identified (104 bits) | cool, dry, fan | 16–32 °C | 4 | – | SmartIR |
| [9324](../codes/climate/9324.json) | Hitachi | RAS-22HD | Hitachi | cool, heat, dry | 16–32 °C | 5 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9325](../codes/climate/9325.json) | Hitachi | Unknown | Hitachi | cool, fan | 16–30 °C | 5 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [2180](../codes/climate/2180.json) | Hokkaido | LA09-DUAL H1 | Not identified (72 bits) | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [3480](../codes/climate/3480.json) | Hommer | AKIRA GAN/GAG-A128 VL | Gree | cool, heat, fan | 16–30 °C | 4 | – | SmartIR |
| [2840](../codes/climate/2840.json) | HTW | HTWS035IX21D2-R32-I | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1840](../codes/climate/1840.json) | Hualing | KFR-45GW/JNV, KFR-45G/JNV | TCL 112 / Mitsubishi 112 | cool, heat, dry, auto | 16–31 °C | 4 | – | SmartIR |
| [9326](../codes/climate/9326.json) | Hwarin | HG0220E20A (Remote) | Not identified (32 + 32 + 32 bits) | cool, dry, fan, auto | 16–30 °C | 6 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9327](../codes/climate/9327.json) | Hwarin | HG0220E21A (Remote) | Whirlpool / Hisense | cool, heat, dry, fan, auto | 16–30 °C | 6 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [2660](../codes/climate/2660.json) | Hyundai | HSE09PH5V | Samsung | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [2661](../codes/climate/2661.json) | Hyundai | HY6INV | TCL 112 | cool, heat, dry, fan, auto | 16–31 °C | 6 | – | SmartIR |
| [2662](../codes/climate/2662.json) | Hyundai | H-ARI22-09H | Electra / AUX | cool, heat, dry, fan, auto | 16–32 °C | 4 | – | SmartIR |
| [2663](../codes/climate/2663.json) | Hyundai | HR12XP5AS | Not identified (96 bits) | cool, heat, dry, fan, auto | 16–26 °C | 4 | – | SmartIR |
| [2664](../codes/climate/2664.json) | Hyundai | HTAC XA71-I | TCL 112 | cool, heat | 18–24 °C | 4 | – | SmartIR |
| [2200](../codes/climate/2200.json) | IGC | RAK-12NH, RAK-18NH | Whirlpool / Hisense | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [3001](../codes/climate/3001.json) | Insignia | NS-AC06PWH1, NS-AC07PWH1, NS-AC08PWH1 | Midea | cool, dry, fan, auto | 62–86 °F | 4 | – | SmartIR |
| [1480](../codes/climate/1480.json) | Junkers | Excellence | Gree | cool, heat, auto | 16–30 °C | 4 | – | SmartIR |
| [1481](../codes/climate/1481.json) | Junkers | Excellence | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [3360](../codes/climate/3360.json) | Kaden | KS09, KS12, KS18, KS24, KS28 | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [3680](../codes/climate/3680.json) | Kaysun | RG10B(D)/BGEF (Remote), Samsung AR3500 Series | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 6 | – | SmartIR |
| [1740](../codes/climate/1740.json) | Kelvinator | KSV25HRG | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 5 | – | SmartIR |
| [1741](../codes/climate/1741.json) | Kelvinator | KSV26CRC, KSV26HRC, KSV35CRC, KSV35HRC, KSV53HRC, KSV62HRC, KSV70CRC, KCV70HRC, KSV80HRC | Gree | cool, heat, dry, fan, auto | 16–30 °C | 6 | – | SmartIR |
| [7740](../codes/climate/7740.json) | Kelvinator | KSV25HWH | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 5 | – | SmartIR |
| [3020](../codes/climate/3020.json) | Klasse | DOZ-S06JT | Not identified (112 + 112 bits) | cool, dry, fan | 16–31 °C | 5 | – | SmartIR |
| [2700](../codes/climate/2700.json) | Kolin | RC-M7B1 (remote), KSA-D201, KSA-D252, KSA-D562, KSA-D912, KSA-D202, KSA-D322, KSA-D632, KSA-20D, KSA-D362, KSA-D682, KSA-25D, KSA-D452, KSA-D782 | Not identified (64 bits) | cool | 25–31 °C | 3 | yes | SmartIR |
| [8700](../codes/climate/8700.json) | Kolin | KAG-145RSINV | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [2620](../codes/climate/2620.json) | Komeco | Unknown | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [2580](../codes/climate/2580.json) | KOREL | KSAL2-09DCEH | Electra / AUX | cool, heat, dry, fan, auto | 16–32 °C | 5 | – | SmartIR |
| [2160](../codes/climate/2160.json) | Lennox | 2018, 2019 | Toshiba | cool, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [2161](../codes/climate/2161.json) | Lennox | LNMTE026V2 | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [2162](../codes/climate/2162.json) | Lennox | LNINVE052, LNINVC052 | Gree | cool, heat, dry, fan, auto | 16–30 °C | 6 | – | SmartIR |
| [1060](../codes/climate/1060.json) | LG | R09AWN, R24AWN, E09EK | LG | cool, heat, dry, fan, auto | 18–30 °C | 4 | – | SmartIR |
| [1061](../codes/climate/1061.json) | LG | Unknown | LG | cool, dry, fan, auto | 16–30 °C | 6 | – | SmartIR |
| [1062](../codes/climate/1062.json) | LG | P12RK, A06AWV | LG | cool, heat, dry, fan, auto | 18–30 °C | 4 | – | SmartIR |
| [1063](../codes/climate/1063.json) | LG | P12EP1, NF242C2 | LG | cool, heat, dry, fan, auto | 18–30 °C | 6 | – | SmartIR |
| [1064](../codes/climate/1064.json) | LG | Unknown | LG | cool, dry | 18–30 °C | 3 | – | SmartIR |
| [1065](../codes/climate/1065.json) | LG | LG080EC, LG100EC, LG150EC, LG200EC | LG | cool, dry, fan, auto | 16–30 °C | 3 | – | SmartIR |
| [1066](../codes/climate/1066.json) | LG | LA090HYV, LA120HYV, LAN090HYV, LAN120HYV | LG | cool, heat, dry, fan, auto | 18–30 °C | 6 | – | SmartIR |
| [1067](../codes/climate/1067.json) | LG | W12TCM | LG | cool, heat, fan | 18–30 °C | 2 | – | SmartIR |
| [1068](../codes/climate/1068.json) | LG | AKB74295303 | LG | cool, dry, fan, auto | 18–30 °C | 6 | – | SmartIR |
| [1069](../codes/climate/1069.json) | LG | AKB74295304 | LG | cool, heat, dry, fan | 18–30 °C | 4 | – | SmartIR |
| [1070](../codes/climate/1070.json) | LG | PC09SQ NSJ | LG | cool, heat, dry, fan, auto | 18–30 °C | 4 | – | SmartIR |
| [1071](../codes/climate/1071.json) | LG | CQ18NA0 | LG | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1437) |
| [1083](../codes/climate/1083.json) | LG | RAS-32CNH2 | Hitachi | cool, heat, dry | 16–32 °C | 4 | – | SmartIR |
| [4060](../codes/climate/4060.json) | LG | G09LH | Xiaomi's own format | cool, heat, dry | 18–30 °C | 4 | – | SmartIR |
| [7062](../codes/climate/7062.json) | LG | P12RK | LG | cool, dry | 18–30 °C | 4 | – | SmartIR |
| [7065](../codes/climate/7065.json) | LG | LG080EC, LG100EC, LG150EC, LG200EC | LG | cool, dry, fan, auto | 16–30 °C | 3 | – | SmartIR |
| [9328](../codes/climate/9328.json) | LG | LT1430CNR | Not identified (28 bits) | cool | 16–30 °C | 3 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9329](../codes/climate/9329.json) | MAXE | RC-04 (Remote) | Not identified (14 + 14 bits) | cool, dry, fan | 19–27 °C | 1 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9330](../codes/climate/9330.json) | MAXE | RC-05 (Remote) | Not identified (44 + 44 bits) | cool, dry, fan | 19–27 °C | 1 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1380](../codes/climate/1380.json) | Midea | Unknown | Coolix | cool, heat, fan, auto | 18–30 °C | 3 | – | SmartIR |
| [1381](../codes/climate/1381.json) | Midea | Unknown | Coolix | cool, heat | 18–28 °C | 3 | – | SmartIR |
| [1382](../codes/climate/1382.json) | Midea | MSY-12HRDN1 | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1383](../codes/climate/1383.json) | Midea | KFR-35G | Coolix | cool, heat, dry, auto | 17–30 °C | 4 | – | SmartIR |
| [1384](../codes/climate/1384.json) | Midea | MSMACU-18HRFN1-QRD0GW | Coolix | cool, heat | 18–25 °C | 4 | – | SmartIR |
| [1385](../codes/climate/1385.json) | Midea | R11HG/E | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1386](../codes/climate/1386.json) | Midea | KFR-32GW | Coolix | cool, heat | 17–30 °C | 5 | – | SmartIR |
| [1387](../codes/climate/1387.json) | Midea | RG70E/BGEF (Remote) | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1388](../codes/climate/1388.json) | Midea | 42MAQA09S5 | Coolix | cool, heat, dry, auto | 17–30 °C | 1 | – | SmartIR |
| [1389](../codes/climate/1389.json) | Midea | MAP05R1WWT | Coolix | cool, dry, fan, auto | 62–86 °C | 3 | – | SmartIR |
| [1390](../codes/climate/1390.json) | Midea | RG52C1/BGE (Remote) | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1391](../codes/climate/1391.json) | Midea | RG58E3/BGEF | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1392](../codes/climate/1392.json) | Midea | MPD-12CRN7 | Midea | cool, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1393](../codes/climate/1393.json) | Midea | MPPHB-09CRN7-QB6-N | Midea | cool, heat, dry, fan | 17–30 °C | 4 | – | SmartIR |
| [1394](../codes/climate/1394.json) | Midea | RG70C/BGEF (Remote), Samsung ARXXTSHQBURN, Qlima SJ-A 2522, Grundig GIN120, BGH BSE23CNS, Electrolux EXP12HN1WI, Toshiba RAS-12U2KH3S-EE, Kolin KSM-IW10-AE, Zanussi ZACS/I-09 HS/N1 | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1395](../codes/climate/1395.json) | Midea | RG57A6/BGEF (Remote), MSAB-07HRN8-C (RG10B(B)/BGEF remote) | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 5 | – | SmartIR |
| [1396](../codes/climate/1396.json) | Midea | MI2-56GDN1 | Coolix | cool, heat, dry | 17–30 °C | 5 | yes | SmartIR |
| [1397](../codes/climate/1397.json) | Midea | RG51G5/CEU1 | Midea | cool, dry, fan, auto | 62–86 °F | 4 | – | SmartIR |
| [1832](../codes/climate/1832.json) | Midea | Dreo DR-HAC001, Midea U-Shaped AC, MVP-30-HP-230-25, MVP-36-HP-230-25, EZPRO-24-HP-23016, EZPRO-12-HP-11516, Midea RG10F2(D2)/BGEFU1 (remote), Midea RG10B(B)/BGEF (remote), Midea/Dreo RG10B(K1)/BGEFU1 (remote) | Coolix | cool, heat, fan, auto | 18–30 °C | 4 | – | SmartIR |
| [4380](../codes/climate/4380.json) | Midea | MCD-24HRN1-Q1 | Xiaomi's own format | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [4381](../codes/climate/4381.json) | Midea | RG70C1/BGEF | Xiaomi's own format | cool | 17–30 °C | 4 | – | SmartIR |
| [7386](../codes/climate/7386.json) | Midea | KFR-32GW | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 5 | – | SmartIR |
| [8211](../codes/climate/8211.json) | Midea | RG10B(D1)/BGEFU1 (Remote) | Midea | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [2100](../codes/climate/2100.json) | Mirage | Magnum Inverter 19 | Coolix | cool | 17–30 °C | 4 | – | SmartIR |
| [2560](../codes/climate/2560.json) | Mistral | MPAC15CY28 | Not identified (72 bits) | cool, dry, fan | 16–30 °C | 3 | yes | SmartIR |
| [1122](../codes/climate/1122.json) | Mitsubishi | MSZ-AP50VGKD, MSZ-AP60VGKD | Mitsubishi Electric | cool, heat | 10–31 °C | 6 | – | SmartIR |
| [1124](../codes/climate/1124.json) | Mitsubishi | MSZ-SF25VE3, MSZ-SF35VE3, MSZ-SF42VE3, MSZ-SF50VE3, MSZ-AP15VGD, MSZ-AP20VG, MSZ-AP20VGD, MSZ-AP25VGD, MSZ-AP60VGD2, MSZ-AP60VGKD2, MSZ-AP71VGD2, MSZ-AP71VGKD2, MSZ-AP80VGD2, MSZ-AP80VGKD2 | Mitsubishi Electric | cool, heat, dry, fan, auto | 16–31 °C | 6 | – | SmartIR |
| [1135](../codes/climate/1135.json) | Mitsubishi | MSZ-GE60VAD, MSZ-GE71VAD, MSZ-GE80VAD | Mitsubishi Electric | cool, heat, dry, fan, auto | 16–31 °C | 6 | – | SmartIR |
| [1139](../codes/climate/1139.json) | Mitsubishi | MLZ-KP09NA2, MLZ-KP18NA2 | Mitsubishi Electric | cool, heat | 61–88 °C | 1 | – | SmartIR |
| [7124](../codes/climate/7124.json) | Mitsubishi | MSZ-SF25VE3, MSZ-SF35VE3, MSZ-SF42VE3, MSZ-SF50VE3, MSZ-AP20VG, MSZ-AP25VGD | Mitsubishi Electric | cool, heat, dry, fan, auto | 16–31 °C | 6 | – | SmartIR |
| [1120](../codes/climate/1120.json) | Mitsubishi Electric | MSZ-GL25VGD, MSZ-GL35VGD, MSZ-GL42VGD, MSZ-GL50VGD, MSZ-GL60VGD, MSZ-GL71VGD, MSZ-GL80VGD | Mitsubishi Electric | cool, heat, dry | 16–30 °C | 4 | – | SmartIR |
| [1121](../codes/climate/1121.json) | Mitsubishi Electric | MSZ-GA35VA | Mitsubishi Electric | cool | 16–31 °C | 4 | – | SmartIR |
| [1123](../codes/climate/1123.json) | Mitsubishi Electric | SRK25ZSX-SRC25ZSX | Mitsubishi Heavy 152 | cool, heat | 18–26 °C | 5 | – | SmartIR |
| [1125](../codes/climate/1125.json) | Mitsubishi Electric | MLZ-KP25VF, MLZ-KP35VF, MLZ-KP50VF | Mitsubishi Electric | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [1126](../codes/climate/1126.json) | Mitsubishi Electric | MSX09-NV II, MSH-07RV, MSH-12RV, MS-24RV | TCL 112 / Mitsubishi 112 | cool, dry, fan, auto | 16–31 °C | 4 | – | SmartIR |
| [1127](../codes/climate/1127.json) | Mitsubishi Electric | MSZ-HJ25VA | Mitsubishi Electric | cool, heat | 16–31 °C | 5 | – | SmartIR |
| [1128](../codes/climate/1128.json) | Mitsubishi Electric | MSZ-HJ25VA, MSZ-HJ35VA | Mitsubishi Electric | cool, heat, dry, fan | 16–31 °C | 5 | – | SmartIR |
| [1129](../codes/climate/1129.json) | Mitsubishi Electric | MSZ-GE22VA, MSZ-EF12NAW | Mitsubishi Electric | cool, heat, dry, auto | 16–31 °C | 6 | yes | SmartIR |
| [1130](../codes/climate/1130.json) | Mitsubishi Electric | MS-SGD18VC | Mitsubishi Electric | cool, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [1131](../codes/climate/1131.json) | Mitsubishi Electric | PAR-FL32MA | Mitsubishi Electric 136 | cool, dry, fan | 19–30 °C | 4 | – | SmartIR |
| [1132](../codes/climate/1132.json) | Mitsubishi Electric | MSC-A12YV | TCL 112 / Mitsubishi 112 | cool, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [1134](../codes/climate/1134.json) | Mitsubishi Electric | MG-GN18VF, MS-GN18VF, MS-GN13VF | Mitsubishi Electric | cool, dry, fan | 16–31 °C | 5 | – | SmartIR |
| [1136](../codes/climate/1136.json) | Mitsubishi Electric | MSXY-FP10VG, MSXY-FP13VG, MSXY-FP18VG | Mitsubishi Electric | cool, dry, fan | 16–31 °C | 6 | yes | SmartIR |
| [1137](../codes/climate/1137.json) | Mitsubishi Electric | MSZ-HR35VF (remote RH18A 903AL), MSZ-HR50VF, RH18A 948CL (Remote) | Mitsubishi Electric | cool, heat, dry, fan | 16–31 °C | 5 | yes | SmartIR |
| [1138](../codes/climate/1138.json) | Mitsubishi Electric | Remote KM09D/166901 | Mitsubishi Electric | cool, heat, dry, fan | 16–31 °C | 5 | – | SmartIR |
| [1141](../codes/climate/1141.json) | Mitsubishi Electric | MSZ-HR35VF (remote RH18A 247BL) | Mitsubishi Electric | cool, heat, dry, fan | 16–31 °C | 5 | yes | SmartIR |
| [1142](../codes/climate/1142.json) | Mitsubishi Electric | MSZ-WR24NA, MSZ-HM18NA-U1, MSZ-HM24NA-U1, MSZ-WR24NA-U1, MUZ-HM18NA, MUZ-HM24NA, NTXWMT18A112AA, NTXWMT24A112AA, NTXSMT18A112AB, NTXSMT24A112AA | Mitsubishi Electric | cool, heat, dry | 61–88 °F | 5 | yes | SmartIR |
| [1143](../codes/climate/1143.json) | Mitsubishi Electric | MSXY-FN18VE | Mitsubishi Electric | cool, dry, fan | 16–31 °C | 6 | yes | SmartIR |
| [4124](../codes/climate/4124.json) | Mitsubishi Electric | MSZ-SF25VE3, MSZ-SF35VE3, MSZ-SF42VE3, MSZ-SF50VE3, MSZ-AP20VG, MSZ-AP25VGD | Xiaomi's own format | cool, heat, dry, auto | 18–30 °C | 3 | – | SmartIR |
| [4129](../codes/climate/4129.json) | Mitsubishi Electric | DXK18Z1-S | Xiaomi's own format | cool, heat, dry, auto | 18–30 °C | 4 | – | SmartIR |
| [5140](../codes/climate/5140.json) | Mitsubishi Electric | MSC-A12WV | TCL 112 / Mitsubishi 112 | cool, heat, dry | 16–31 °C | 4 | yes | SmartIR |
| [6668](../codes/climate/6668.json) | Mitsubishi Electric | Remote SG15H | Mitsubishi Electric | cool, heat, dry, fan | 16–31 °C | 1 | – | SmartIR |
| [8200](../codes/climate/8200.json) | Mitsubishi Electric | MSZ-HR25VF, MSZ-HR35VF | Mitsubishi Electric | cool, heat, dry, fan | 16–31 °C | 5 | yes | SmartIR |
| [8201](../codes/climate/8201.json) | Mitsubishi Electric | MSY-GE13VA, MSY-GE15VA, MSY-GE15VE | Mitsubishi Electric | cool, dry, fan, auto | 16–31 °C | 6 | yes | SmartIR |
| [8209](../codes/climate/8209.json) | Mitsubishi Electric | MSZ-AP25VDG2, MSZ-AP25VDKG2, MSZ-AP35VDG2, MSZ-AP35VDKG2, MSZ-AP42VDG2, MSZ-AP42VDKG2, MSZ-AP50VDG2, MSZ-AP50VDKG2 | Mitsubishi Electric | cool, heat, dry, fan, auto | 16–31 °C | 6 | yes | SmartIR |
| [8210](../codes/climate/8210.json) | Mitsubishi Electric | MSZ-FH Remote SG15C | Mitsubishi Electric | cool, heat, dry, fan, auto | 16–31 °C | 6 | yes | SmartIR |
| [8214](../codes/climate/8214.json) | Mitsubishi Electric | MSZ-GA25VA, MSZ-GA35VA | Mitsubishi Electric | cool, heat, dry, auto | 16–31 °C | 5 | yes | SmartIR |
| [9331](../codes/climate/9331.json) | Mitsubishi Electric | MSY-GM18VA, MSY-GE10VA, MSY-GH13VA | Mitsubishi Electric | cool | 16–31 °C | 5 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9332](../codes/climate/9332.json) | Mitsubishi Electric | MSZ-FH35VE2 | Mitsubishi Electric | cool, heat, fan | 16–31 °C | 6 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9333](../codes/climate/9333.json) | Mitsubishi Electric | MSZ-FS06NA, MSZ-FS09NA, MSZ-FS12NA, MSZ-FS15NA, MSZ-FS18NA | Mitsubishi Electric | cool, heat, dry, fan, auto | 61–88 °F | 6 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9334](../codes/climate/9334.json) | Mitsubishi Electric | MSZ-WN35VA | Mitsubishi Electric | cool, heat, dry, fan | 16–30 °C | 5 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1133](../codes/climate/1133.json) | Mitsubishi Electric Starmex | MSXY-FN10VE, MSXY-FN07VE, MSXY-FN13VE, MSXY-FN18VE | Mitsubishi Electric | cool, dry, fan | 16–31 °C | 6 | yes | SmartIR |
| [1680](../codes/climate/1680.json) | Mitsubishi Heavy | SRK25ZJ-S1, SRK13CRV-S1 | Mitsubishi Heavy 88 | cool, heat, dry | 18–30 °C | 4 | – | SmartIR |
| [1681](../codes/climate/1681.json) | Mitsubishi Heavy | SRK71ZK-S | Mitsubishi Heavy 88 | cool, heat, dry | 18–30 °C | 5 | – | SmartIR |
| [1682](../codes/climate/1682.json) | Mitsubishi Heavy | SRKM25H, SRK40HBE, RKS502A502, RKS502A503 | Not identified (48 bits) | cool, heat, dry | 18–30 °C | 4 | – | SmartIR |
| [1683](../codes/climate/1683.json) | Mitsubishi Heavy | DXK12ZMA-S | Mitsubishi Heavy 152 | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [1685](../codes/climate/1685.json) | Mitsubishi Heavy | SRK50ZS-S, SRK-2824T | Mitsubishi Heavy 152 | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | SmartIR |
| [1686](../codes/climate/1686.json) | Mitsubishi Heavy | SRK20ZSA-W, SRK25ZSA-W, SRK35ZSA-W, SRK50ZSA-W | Mitsubishi Heavy 152 | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [1687](../codes/climate/1687.json) | Mitsubishi Heavy | SRK35ZJX-S, SRK20ZJX-S | Mitsubishi Heavy 88 | cool, heat, dry | 18–30 °C | 4 | – | SmartIR |
| [1688](../codes/climate/1688.json) | Mitsubishi Heavy | SRK25ZSP-W, SRK35ZSP-W, SRK45ZSP-W | Mitsubishi Heavy 88 | cool, heat, dry, fan, auto | 18–30 °C | 4 | – | SmartIR |
| [1689](../codes/climate/1689.json) | Mitsubishi Heavy | DXK12ZSA-W | Mitsubishi Heavy 152 | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | SmartIR |
| [1690](../codes/climate/1690.json) | Mitsubishi Heavy | FDUM VF2 | Not identified (160 bits) | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | SmartIR |
| [1691](../codes/climate/1691.json) | Mitsubishi Heavy | SRK71ZRA-W | Mitsubishi Heavy 152 | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [1692](../codes/climate/1692.json) | Mitsubishi Heavy | DXK12Z3-S, DXK09Z5-S, DXK15Z5-S | Mitsubishi Heavy 88 | cool, heat, dry, fan | 18–30 °C | 4 | – | SmartIR |
| [1693](../codes/climate/1693.json) | Mitsubishi Heavy | SRK71ZEA-S1 | Mitsubishi Heavy 88 | cool, heat, dry, fan | 18–30 °C | 5 | – | SmartIR |
| [6686](../codes/climate/6686.json) | Mitsubishi Heavy | SRK20ZSA-W, SRK25ZSA-W, SRK35ZSA-W, SRK50ZSA-W, SRK35ZS-W | Mitsubishi Heavy 152 | cool, heat, dry, fan, auto | 18–30 °C | 5 | – | SmartIR |
| [1684](../codes/climate/1684.json) | Mitsubishi Heavy Industries | DXK24ZRA | Mitsubishi Heavy 152 | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [3220](../codes/climate/3220.json) | Mundoclima | MUPR-09-H9A, MUPR-12-H9A, MUPR-18-H9A, MUPR-24-H9A, MUPR-09-H5A, MUPR-12-H5A, MUPR-18-H5A, MUPR-24-H5A | Electra / AUX | cool, heat, dry, fan, auto | 16–32 °C | 4 | – | SmartIR |
| [3540](../codes/climate/3540.json) | Mystery | MTH12CT-W3D2 | TCL 112 | cool, heat, dry, fan, auto | 16–31 °C | 8 | yes | SmartIR |
| [9344](../codes/climate/9344.json) | Noblex | NBX32H18N | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | yes | [Generated](../README.md#air-conditioners-from-a-protocol) |
| [3640](../codes/climate/3640.json) | Olimpia Splendid | Unico (LCD remote, 11-byte IR protocol) | Not identified (88 bits) | cool, heat, dry, fan, auto | 16–30 °C | 4 | yes | SmartIR |
| [3641](../codes/climate/3641.json) | Olimpia Splendid | Unico Master (short 71-bit IR protocol) | Not identified (71 bits) | cool, heat, dry, fan, auto | 16–30 °C | 4 | yes | SmartIR |
| [1020](../codes/climate/1020.json) | Panasonic | CS-CE7HKEW, CS-CE9HKEW, CS-CE12HKEW, CS-PC24MKF, CS-C24PKF | Panasonic | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [1021](../codes/climate/1021.json) | Panasonic | CS-RE9GKE, CS-RE12GKE, CS-RE9PKR, CSCU-Z25TKR | Panasonic | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [1022](../codes/climate/1022.json) | Panasonic | CS-Z25TK | Panasonic | cool, heat, dry | 16–30 °C | 4 | – | SmartIR |
| [1023](../codes/climate/1023.json) | Panasonic | CS-HE9JKE, CS-HE12JKE, CS-HE9LKE | Panasonic | cool, heat, fan, auto | 16–30 °C | 6 | – | SmartIR |
| [1024](../codes/climate/1024.json) | Panasonic | CS-MRE7MKE | Panasonic | cool, heat, dry, auto | 16–30 °C | 4 | – | SmartIR |
| [1025](../codes/climate/1025.json) | Panasonic | CS-E18FKR | Panasonic | cool, heat, auto | 18–25 °C | 1 | – | SmartIR |
| [1026](../codes/climate/1026.json) | Panasonic | CS-PC12QKT | Panasonic | cool, dry, auto | 16–30 °C | 4 | – | SmartIR |
| [1027](../codes/climate/1027.json) | Panasonic | CS-SA9CKP, CS-E12CKP | Not identified (32 + 32 + 32 bits) | cool, heat, dry | 16–30 °C | 4 | – | SmartIR |
| [1028](../codes/climate/1028.json) | Panasonic | CS-U9RKR, CS-U12RKR | Panasonic | cool, fan, auto | 16–30 °C | 6 | – | SmartIR |
| [1029](../codes/climate/1029.json) | Panasonic | CS-LJ22~LJ90BA2(YA2) | Panasonic | cool, heat, dry, auto | 16–30 °C | 6 | – | SmartIR |
| [1030](../codes/climate/1030.json) | Panasonic | CS-E12JKDW | Panasonic | cool, heat, dry, auto | 16–30 °C | 6 | yes | SmartIR |
| [1031](../codes/climate/1031.json) | Panasonic | SRK25ZMP-S, SRK35ZMP-S, SRK45ZMP-S | Mitsubishi Heavy 88 | cool, heat, fan, auto | 18–30 °C | 4 | – | SmartIR |
| [1032](../codes/climate/1032.json) | Panasonic | CS-CU-HU18YKYF | Panasonic | cool, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1033](../codes/climate/1033.json) | Panasonic | CS-UZ34VKE | Panasonic | cool, heat, dry, auto | 16–30 °C | 7 | yes | SmartIR |
| [1034](../codes/climate/1034.json) | Panasonic | CS-MKS7NKU, CS-MKS9NKU, CS-MKS12NKU | Sanyo 152 | cool, dry, fan | 16–30 °C | 4 | yes | SmartIR |
| [1035](../codes/climate/1035.json) | Panasonic | CW-HU70ZA (tested; remote ACXA75C20160), CW-HU90ZA, CW-HU120ZA, CW-HU180ZA, CW-HU70AA, CW-HU90AA, CW-HU120AA, CW-HU180AA, CW-HZ70AA, CW-HZ90AA, CW-HZ180AA | Panasonic | cool, heat, dry, auto | 16–30 °C | 6 | yes | SmartIR |
| [1036](../codes/climate/1036.json) | Panasonic | CS-E24DKR, CU-E24DKR, A75C2616 (Remote) | Panasonic | cool, heat, dry, fan, auto | 16–30 °C | 6 | yes | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1631) |
| [7032](../codes/climate/7032.json) | Panasonic | A75C428 (Remote) (Not Tested), A75C443 (Remote), A75C559 (Remote) (Not Tested), A75C598 (Remote) (Not Tested) | Not identified (32 + 32 + 7 bits) | cool, heat, dry, auto | 16–30 °C | 4 | – | SmartIR |
| [9335](../codes/climate/9335.json) | Panasonic | A75C3190 (Remote) | Panasonic | cool, heat | 16–30 °C | 7 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9336](../codes/climate/9336.json) | Panasonic | S-100PK2E5B | Not identified (128 bits) | cool, heat, dry, fan, auto | 16–30 °C | 6 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [3300](../codes/climate/3300.json) | PARKAIR | DI-A | Electra / AUX | cool, fan | 16–30 °C | 4 | – | SmartIR |
| [2820](../codes/climate/2820.json) | Pearl | EXGC24FCBC1 | Daikin 64 | cool, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [3000](../codes/climate/3000.json) | Philco | Philco AC | Not identified (120 bits) | cool, heat, auto | 16–32 °C | 4 | yes | SmartIR |
| [2040](../codes/climate/2040.json) | Pioneer | WYS018GMFI17RL, WYS009GMFI17RL, CB018GMFILCFHD, CB012GMFILCFHD | Midea | cool, heat, dry, fan, auto | 62–86 °C | 4 | – | SmartIR |
| [2041](../codes/climate/2041.json) | Pioneer | WT018GLFI19HLD | TCL 112 | cool, heat, dry, fan, auto | 61–88 °C | 8 | – | SmartIR |
| [2260](../codes/climate/2260.json) | Profio | Unknown | Not identified (112 bits) | cool, heat, dry, fan, auto | 16–31 °C | 4 | – | SmartIR |
| [1820](../codes/climate/1820.json) | Riello | WSI XN, RAR-3U4 | Hitachi | cool, heat, dry, fan | 16–32 °C | 4 | – | SmartIR |
| [3600](../codes/climate/3600.json) | Riello | AARIA START | Haier 176 | cool, heat, dry | 16–30 °C | 4 | yes | SmartIR |
| [2480](../codes/climate/2480.json) | Rotenso | Ukura, Maze (remote) | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1660](../codes/climate/1660.json) | ROYAL | 08HPN1T1 | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1661](../codes/climate/1661.json) | ROYAL | RC-G25HN | TCL 112 | cool, heat, dry, fan | 16–31 °C | 6 | – | SmartIR |
| [2940](../codes/climate/2940.json) | SAGA | SAGA-A-22(CH) | Not identified (96 bits) | cool, heat | 16–32 °C | 4 | yes | SmartIR |
| [1400](../codes/climate/1400.json) | Samsung | Unknown | Samsung | cool, heat, dry, fan, auto | 16–30 °C | 6 | – | SmartIR |
| [1401](../codes/climate/1401.json) | Samsung | AR**HSF/JFS** | Samsung | cool, heat | 16–30 °C | 4 | yes | SmartIR |
| [1402](../codes/climate/1402.json) | Samsung | AR**TSHGAWK | Gree | cool, heat, dry, fan, auto | 16–30 °C | 5 | yes | SmartIR |
| [1403](../codes/climate/1403.json) | Samsung | AR**TXHZ*** | Samsung | cool, heat, dry, fan, auto | 18–30 °C | 5 | yes | SmartIR |
| [1404](../codes/climate/1404.json) | Samsung | AR**TSHZ**** | Samsung | cool, heat, dry, fan | 16–30 °C | 7 | yes | SmartIR |
| [1405](../codes/climate/1405.json) | Samsung | AR**TSHQBURN | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1406](../codes/climate/1406.json) | Samsung | AQV12PWD | Xiaomi's own format | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1407](../codes/climate/1407.json) | Samsung | AR**NXWS*** | Samsung | cool, heat, dry, fan, auto | 16–30 °C | 5 | yes | SmartIR |
| [1408](../codes/climate/1408.json) | Samsung | AR18HSFSAWKNEU Ver.01 | Samsung | cool, heat, dry, fan, auto | 16–30 °C | 6 | yes | SmartIR |
| [1409](../codes/climate/1409.json) | Samsung | AR12NXFPEWQN | Samsung | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1410](../codes/climate/1410.json) | Samsung | RG10A/BGEF (Remote), Senville SENA/09HF/IQ | Coolix | cool, heat, dry, fan, auto | 16–30 °C | 6 | – | SmartIR |
| [1411](../codes/climate/1411.json) | Samsung | ARxxKSF | Samsung | cool, heat, dry, fan, auto | 16–30 °C | 5 | yes | SmartIR |
| [1412](../codes/climate/1412.json) | Samsung | AR18MQFRCWQNTV | Electra / AUX | cool, heat, dry, fan, auto | 16–30 °C | 4 | yes | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1620) |
| [1413](../codes/climate/1413.json) | Samsung | Unknown | Samsung | cool, heat, dry, fan, auto | 16–30 °C | 6 | yes | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1642) |
| [9337](../codes/climate/9337.json) | Samsung | AM018TNVDCH | Samsung | cool, heat, dry, fan, auto | 16–30 °C | 7 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9338](../codes/climate/9338.json) | Samsung | AQV12VBCN | Samsung | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1500](../codes/climate/1500.json) | Sanyo | Unknown | Not identified (96 bits) | cool, heat, fan | 18–30 °C | 4 | – | SmartIR |
| [1501](../codes/climate/1501.json) | Sanyo | SAP-KR124EHEA | Sanyo 152 | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1502](../codes/climate/1502.json) | Sanyo | Old cooling-only unit (40-bit protocol) | Not identified (40 bits) | cool, dry, fan | 18–30 °C | 4 | – | This project |
| [9339](../codes/climate/9339.json) | Sanyo | SAP-KM97GHS5A | Not identified (72 bits) | cool | 16–30 °C | 4 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [9340](../codes/climate/9340.json) | Sanyo | WL-9S0 (Remote) | Not identified (48 bits) | cool, dry | 16–30 °C | 3 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1880](../codes/climate/1880.json) | Saunier Duval | 1 | Gree | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [2080](../codes/climate/2080.json) | Sendo | SND-18/IK | Electra / AUX | cool, heat, dry | 16–32 °C | 4 | – | SmartIR |
| [2860](../codes/climate/2860.json) | Senville | SENA/12HF/IZ | Midea | cool, heat, dry | 17–30 °C | 5 | – | SmartIR |
| [2861](../codes/climate/2861.json) | Senville | SENA/09HF/I, SENA/12HF/I, SENA/18HF/I, SENA/24HF/I | Not identified (99 bits) | cool, heat, dry, fan, auto | 62–86 °F | 4 | – | SmartIR |
| [1300](../codes/climate/1300.json) | Sharp | AY-B22DM | Sharp | cool, heat, dry | 18–32 °C | 5 | – | SmartIR |
| [1301](../codes/climate/1301.json) | Sharp | AY-X13BE | Sharp | cool, heat, dry, fan | 18–32 °C | 4 | – | SmartIR |
| [1302](../codes/climate/1302.json) | Sharp | AY-XP30EJ | Sharp | cool, heat, dry | 18–32 °C | 4 | – | SmartIR |
| [7300](../codes/climate/7300.json) | Sharp | AH-AP9GMY | Sharp | cool, dry, auto | 18–32 °C | 4 | – | SmartIR |
| [9341](../codes/climate/9341.json) | Shinwoo | SFC1-S2.5K, SFC1-S3K, SFC1-S3.5K, SFC1-S4KH, SFC1-S4.5KH | Not identified (76 + 76 bits) | cool, fan | 18–30 °C | 5 | yes | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [3280](../codes/climate/3280.json) | Sigma | SGS32H13NE | Gree | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [8206](../codes/climate/8206.json) | Silvercrest | SMK 7000 B2 | Not identified (56 bits) | cool, dry, fan | 16–31 °C | 2 | yes | SmartIR |
| [1860](../codes/climate/1860.json) | Simbio | Unknown | TCL 112 / Mitsubishi 112 | cool, heat | 16–31 °C | 4 | – | SmartIR |
| [1420](../codes/climate/1420.json) | Sintech | KFR-34GW | TCL 112 / Mitsubishi 112 | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [1360](../codes/climate/1360.json) | Springer | Split Hi Wall Maxiflex | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1220](../codes/climate/1220.json) | Sungold | Unknown | Midea | cool, heat | 62–86 °C | 4 | – | SmartIR |
| [1340](../codes/climate/1340.json) | Tadiran | Unknown | Not identified (64 + 64 bits) | cool, heat, fan | 16–30 °C | 3 | – | SmartIR |
| [1341](../codes/climate/1341.json) | Tadiran | TAC490 | Not identified (64 + 64 bits) | cool, heat | 18–32 °C | 3 | – | SmartIR |
| [1342](../codes/climate/1342.json) | Tadiran | Tadiran-10i/15i/inv220a | Gree | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [1343](../codes/climate/1343.json) | Tadiran | Alpha Series | Gree | cool, heat, fan | 16–30 °C | 4 | – | SmartIR |
| [1344](../codes/climate/1344.json) | Tadiran | Remote Control YB1FA, Tadiran Inverter | Gree | cool, heat, dry, fan, auto | 16–30 °C | 5 | yes | SmartIR |
| [1345](../codes/climate/1345.json) | Tadiran | TAC 297 | Not identified (64 + 64 bits) | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1346](../codes/climate/1346.json) | Tadiran | TAC 297H V3.2 | Not identified (64 + 64 bits) | cool, heat | 16–32 °C | 4 | – | SmartIR |
| [1347](../codes/climate/1347.json) | Tadiran | WK-CU-0903 (Remote), Tadiran Spirit | Not identified (64 + 64 bits) | cool, heat | 16–32 °C | 3 | – | SmartIR |
| [1560](../codes/climate/1560.json) | Tadiran | WIND 3P | Not identified (64 + 64 bits) | cool, heat, fan | 16–30 °C | 3 | – | SmartIR |
| [1900](../codes/climate/1900.json) | TCL | TAC-12CHSD/XA21I | TCL 112 | cool, heat | 16–31 °C | 1 | – | SmartIR |
| [1901](../codes/climate/1901.json) | TCL | TAC-12CHSD/XA71IN | TCL 112 | cool, heat, dry, fan | 16–31 °C | 2 | – | SmartIR |
| [1902](../codes/climate/1902.json) | TCL | TAC-09CSA/KEI, TAC-12CSA/KEI, TAC-18CSA/KEI, TAC-22CSA/KEI | TCL 112 | cool, heat, dry, fan, auto | 16–31 °C | 4 | yes | SmartIR |
| [2120](../codes/climate/2120.json) | Technibel | MPAF13A0R5IAA | Not identified (90 bits) | cool, heat, dry, fan, auto | 10–32 °C | 4 | – | SmartIR |
| [4800](../codes/climate/4800.json) | TechnoLux | KFR-25GW/F | Xiaomi's own format | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [3660](../codes/climate/3660.json) | Teco | Teco AC | Fujitsu | cool, heat, dry, fan, auto | 16–30 °C | 5 | – | SmartIR |
| [1620](../codes/climate/1620.json) | Tornado | Super - Inverter A, i, Inverter, Inverter A, Super Design, Super Plasma, Gold i, Multi ON-OFF, Multi Inverter, Super Gold i, Plasma Gold | Coolix | cool, heat, auto | 18–30 °C | 3 | – | SmartIR |
| [1621](../codes/climate/1621.json) | Tornado | Super Legend 40 | Whirlpool / Hisense | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [1622](../codes/climate/1622.json) | Tornado | Master-22 X | Electra / AUX | cool, heat | 16–32 °C | 4 | yes | SmartIR |
| [1623](../codes/climate/1623.json) | Tornado | Inverter VRF | Not identified (96 bits) | cool, heat | 16–30 °C | 3 | – | SmartIR |
| [1624](../codes/climate/1624.json) | Tornado | Super Legend 40 | Whirlpool / Hisense | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [1625](../codes/climate/1625.json) | Tornado | Inverter VRF BOX | Not identified (96 bits) | cool, heat | 16–30 °C | 3 | – | SmartIR |
| [1626](../codes/climate/1626.json) | Tornado | MASTER-35 X 1PH | Electra / AUX | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [1627](../codes/climate/1627.json) | Tornado | MASTER-12A PLUS | Whirlpool / Hisense | cool, heat, dry, auto | 18–32 °C | 4 | – | SmartIR |
| [9342](../codes/climate/9342.json) | Tornado | Unknown | Whirlpool / Hisense | cool, heat | 16–30 °C | 1 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1260](../codes/climate/1260.json) | Toshiba | RAS-13NKV-E / RAS-13NAV-E, RAS-13NKV-A / RAS-13NAV-A, RAS-16NKV-E / RAS-16NAV-E, RAS-16NKV-A / RAS-16NAV-A, RAS-M10SKV-E | Toshiba | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [1261](../codes/climate/1261.json) | Toshiba | WH-TA05NE, WH-TA11EJ | Toshiba | cool, heat, dry, fan, auto | 17–30 °C | 6 | – | SmartIR |
| [1262](../codes/climate/1262.json) | Toshiba | RAC-PD0812CRRU, RAC-PD1013CWRU, RAC-PD1213CWRU, RAC-PD1414CWRU | Midea | cool, heat, dry, fan, auto | 62–86 °F | 4 | – | SmartIR |
| [1263](../codes/climate/1263.json) | Toshiba | RAS-B07J2KVSG-E, RAS-B10J2KVSG-E, RAS-B13J2KVSG-E, RAS-B10SKVP-E, RAS-B07J2KVG-E | Toshiba | cool, heat, dry, fan, auto | 17–30 °C | 6 | – | SmartIR |
| [1264](../codes/climate/1264.json) | Toshiba | RAS-13SKVR-A | Toshiba | cool, heat, dry, fan, auto | 17–30 °C | 6 | – | SmartIR |
| [1265](../codes/climate/1265.json) | Toshiba | RAS-25SKVP2-ND, RAS-35SKVP2-ND | Toshiba | cool, heat, dry, fan, auto | 17–30 °C | 7 | – | SmartIR |
| [1266](../codes/climate/1266.json) | Toshiba | RAS-M10PKVP-E, RAS-M13PKVP-E, RAS-M16PKVP-E, RAS-M18PKVP-E, RAS-M10PKVP-ND, RAS-M13PKVP-ND, RAS-M16PKVP-ND, RAS-M18PKVP-ND, RAS-07PKVP-E, RAS-10PKVP-E, RAS-13PKVP-E, RAS-16PKVP-E, RAS-18PKVP-E, WH-H06JE (Remote) | Toshiba | cool, heat, dry, fan, auto | 17–30 °C | 6 | – | SmartIR |
| [7260](../codes/climate/7260.json) | Toshiba | RAS-18NKV-E / RAS-18NAV-E | Toshiba | cool, heat, dry, fan, auto | 17–30 °C | 8 | – | SmartIR |
| [9260](../codes/climate/9260.json) | Toshiba | RAS-13NKV-E / RAS-13NAV-E, RAS-13NKV-A / RAS-13NAV-A, RAS-16NKV-E / RAS-16NAV-E, RAS-16NKV-A / RAS-16NAV-A, RAS-M10SKV-E | Toshiba | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1446) |
| [9343](../codes/climate/9343.json) | Toshiba | WH-RA05JJ (Remote) | Toshiba | cool, heat | 18–28 °C | 6 | – | [Copies of SmartIR](COMMUNITY_SOURCES.md) |
| [1200](../codes/climate/1200.json) | Tosot | T09H-SJ | Gree | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [1000](../codes/climate/1000.json) | Toyotomi | AKIRA GAN/GAG-A128 VL | Gree | cool, heat, fan | 16–30 °C | 4 | – | SmartIR |
| [1001](../codes/climate/1001.json) | Toyotomi | AKIRA GAN/GAG-A135FW-M | Not identified (68 bits) | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [1002](../codes/climate/1002.json) | Toyotomi | IZURU TRN-XXXXX | Gree | cool, heat, dry, fan | 16–30 °C | 4 | yes | SmartIR |
| [3560](../codes/climate/3560.json) | Trane | MAMHWUN18A1N0AA | TCL 112 | cool, heat | 16–30 °C | 4 | – | SmartIR |
| [8701](../codes/climate/8701.json) | Trane | MAMHWUN18A1N0AA | TCL 112 | cool, heat | 16–30 °C | 4 | – | [Pull request](https://github.com/litinoveweedle/SmartIR/pull/223) |
| [2760](../codes/climate/2760.json) | Tristar | AC-5400 | Not identified (96 bits) | cool, fan | 16–32 °C | 4 | – | SmartIR |
| [1780](../codes/climate/1780.json) | Trotec | YX1F6 | Gree | cool, dry | 16–30 °C | 4 | – | SmartIR |
| [1781](../codes/climate/1781.json) | Trotec | YX1F | Gree | cool, dry, fan | 16–30 °C | 5 | – | SmartIR |
| [1782](../codes/climate/1782.json) | Trotec | RG57H3(B)/BGCEF-M, PAC 2100 X, PAC 2600 X | Midea | cool, dry, fan, auto | 17–30 °C | 3 | – | SmartIR |
| [1783](../codes/climate/1783.json) | Trotec | PAC 3500 E | Not identified (72 bits) | cool, dry, fan | 16–30 °C | 3 | yes | SmartIR |
| [2140](../codes/climate/2140.json) | Unionaire | Artify | Daikin 64 | cool, heat | 20–28 °C | 5 | – | SmartIR |
| [2440](../codes/climate/2440.json) | Vaillant | ClimaVair VAI 8-025 | Gree | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [6666](../codes/climate/6666.json) | Vaillant | ClimaVair VAI 8-035 | Gree | cool, heat, dry, fan | 16–30 °C | 4 | – | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1422) |
| [3040](../codes/climate/3040.json) | Viessmann | Vitoclima 300-S | Gree | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [8720](../codes/climate/8720.json) | Viomi | KF-26GW/Y4PF5-A5 | Not identified (49 bits) | cool, dry | 16–31 °C | 5 | – | SmartIR |
| [3080](../codes/climate/3080.json) | Voltas | VOLTAS INV/AC 1.5T 183V MZJ3 3S | Not identified (80 bits) | cool, dry, fan | 16–30 °C | 4 | yes | SmartIR |
| [2340](../codes/climate/2340.json) | Vortex | VOR-12C3/407 | Gree | cool, heat, dry, fan | 16–30 °C | 4 | – | SmartIR |
| [2420](../codes/climate/2420.json) | VS | Unknown | Electra / AUX | cool, heat, dry, fan, auto | 16–32 °C | 4 | – | SmartIR |
| [1540](../codes/climate/1540.json) | Whirlpool | SPIS412L | Whirlpool / Hisense | cool, heat | 18–30 °C | 4 | – | SmartIR |
| [1542](../codes/climate/1542.json) | Whirlpool | SPIS412L | Gree | cool, heat, dry, fan | 16–30 °C | 4 | yes | SmartIR |
| [1543](../codes/climate/1543.json) | Whirlpool | ISH-35XC3 (KK34A-1) | Not identified (121 bits) | cool, heat, dry, fan | 16–30 °C | 4 | – | [Pull request](https://github.com/smartHomeHub/SmartIR/pull/1624) |
| [2320](../codes/climate/2320.json) | Whynter | ARC-08WB, ARC-10WB, ARC-126MD, ARC-126MDB, ARC-148MS | Coolix | cool, dry, fan, auto | 62–88 °F | 4 | – | SmartIR |
| [2321](../codes/climate/2321.json) | Whynter | ARC-12S, ARC-12SD, ARC-122DS, ARC-14S, ARC-141BG, ARC-143MX, ARC-101CW | Not identified (32 bits) | cool, dry, fan | 16–32 °C | 4 | – | SmartIR |
| [2322](../codes/climate/2322.json) | Whynter | ARC-14S | Not identified (32 bits) | cool, dry, fan | 16–32 °C | 3 | – | SmartIR |
| [3340](../codes/climate/3340.json) | Wide | WDS12ECO | Not identified (120 bits) | cool, heat, dry, fan | 16–32 °C | 4 | – | SmartIR |
| [3440](../codes/climate/3440.json) | Winia | WRW07CSW, WRW11CSW | Airton | cool, heat, dry, fan | 16–31 °C | 5 | – | SmartIR |
| [2780](../codes/climate/2780.json) | Xiaomi | KFR-35G/F3C1 | Not identified (49 bits) | cool, heat, dry, fan | 16–31 °C | 8 | – | SmartIR |
| [7401](../codes/climate/7401.json) | Yamato | M-HW12, ACiQ-09FM-HH-MD, ACiQ-12FM-HH-MD | Coolix | cool, heat, dry, fan, auto | 17–30 °C | 4 | – | SmartIR |
| [2400](../codes/climate/2400.json) | Yamatsu | YAM-12KDA, AUS-07C53R013L24 | TCL 112 / Mitsubishi 112 | cool, heat, dry, fan | 16–31 °C | 4 | – | SmartIR |
| [2300](../codes/climate/2300.json) | Zanussi | ZH/TT-02 | Not identified (96 bits) | cool, heat, dry, fan, auto | 16–30 °C | 4 | – | SmartIR |
| [2301](../codes/climate/2301.json) | Zanussi | ZACS/I-07 HPF/A17/N1 | Gree | cool, heat | 16–30 °C | 5 | – | SmartIR |
| [3380](../codes/climate/3380.json) | Zephir | DualSplit | Electra / AUX | cool, heat, fan, auto | 16–32 °C | 4 | – | SmartIR |
