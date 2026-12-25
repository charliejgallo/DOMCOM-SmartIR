## Available codes for Climate devices

The following are the code files created by the amazing people in the community. Before you start creating your own code file, try if one of them works for your device. **Please clone this repo and open Pull Request to include your own working and not included codes in the supported models.** Contributing to your own code files is most welcome.

Files 9300 to 9343 come from [copies of SmartIR](COMMUNITY_SOURCES.md) and were checked on a computer, but not on the devices by us.

Files 9344 (Noblex) and 9345 (BGH, Hisense and Tadiran units sold in Argentina that work with the BGH Smart Control HPA-4911) were not captured: `tools/generate_climate.py` made them from the description of their protocols. They were checked on a computer, but not on the devices by us.

In 9345 the same signal turns the unit on and off, so Home Assistant has to know which one it is. If the unit was turned on or off with its own remote, they get out of step and the button does the opposite: turn it on or off once with the remote to fix it, or set a power sensor to avoid it.

| File | Manufacturer | Models | Controller |
| ---- | ------------ | ------ | ---------- |
| 1000.json | Toyotomi | AKIRA GAN/GAG-A128 VL | Broadlink |
| 1001.json | Toyotomi | AKIRA GAN/GAG-A135FW-M | Broadlink |
| 1002.json | Toyotomi | IZURU TRN-XXXXX | Broadlink |
| 1020.json | Panasonic | CS-CE7HKEW, CS-CE9HKEW, CS-CE12HKEW, CS-PC24MKF, CS-C24PKF | Broadlink |
| 1021.json | Panasonic | CS-RE9GKE, CS-RE12GKE, CS-RE9PKR, CSCU-Z25TKR | Broadlink |
| 1022.json | Panasonic | CS-Z25TK | Broadlink |
| 1023.json | Panasonic | CS-HE9JKE, CS-HE12JKE, CS-HE9LKE | Broadlink |
| 1024.json | Panasonic | CS-MRE7MKE | Broadlink |
| 1025.json | Panasonic | CS-E18FKR | Broadlink |
| 1026.json | Panasonic | CS-PC12QKT | Broadlink |
| 1027.json | Panasonic | CS-SA9CKP, CS-E12CKP | Broadlink |
| 1028.json | Panasonic | CS-U9RKR, CS-U12RKR | Broadlink |
| 1029.json | Panasonic | CS-LJ22~LJ90BA2(YA2) | Broadlink |
| 1030.json | Panasonic | CS-E12JKDW | Broadlink |
| 1031.json | Panasonic | SRK25ZMP-S, SRK35ZMP-S, SRK45ZMP-S | Broadlink |
| 1032.json | Panasonic | CS-CU-HU18YKYF | Broadlink |
| 1033.json | Panasonic | CS-UZ34VKE | Broadlink |
| 1034.json | Panasonic | CS-MKS7NKU, CS-MKS9NKU, CS-MKS12NKU | Broadlink |
| 1035.json | Panasonic | CW-HU70ZA (tested; remote ACXA75C20160), CW-HU90ZA, CW-HU120ZA, CW-HU180ZA, CW-HU70AA, CW-HU90AA, CW-HU120AA, CW-HU180AA, CW-HZ70AA, CW-HZ90AA, CW-HZ180AA | Broadlink |
| 1036.json | Panasonic | CS-E24DKR, CU-E24DKR, A75C2616 (Remote) | Broadlink |
| 1040.json | Ggeneral Electric | Unknown | Broadlink |
| 1041.json | Ggeneral Electric | AE1PH09IWF, AE0PH09IWO, AE1PH12IWF, AE0PH12IWO, AE4PH18IWF, AE4PH18IWF, AE5PH18IWO | Broadlink |
| 1042.json | Ggeneral Electric | ASHA09LCC | Broadlink |
| 1043.json | General Electric | ASWX09LECA | Broadlink |
| 1044.json | General Electric | AHD08LXW1 | Broadlink |
| 1060.json | LG | R09AWN, R24AWN, E09EK | Broadlink |
| 1061.json | LG | Unknown | Broadlink |
| 1062.json | LG | P12RK, A06AWV | Broadlink |
| 1063.json | LG | P12EP1, NF242C2 | Broadlink |
| 1064.json | LG | Unknown | Broadlink |
| 1065.json | LG | LG080EC, LG100EC, LG150EC, LG200EC | Broadlink |
| 1066.json | LG | LA090HYV, LA120HYV, LAN090HYV, LAN120HYV | Broadlink |
| 1067.json | LG | W12TCM | Broadlink |
| 1068.json | LG | AKB74295303 | Broadlink |
| 1069.json | LG | AKB74295304 | Broadlink |
| 1070.json | LG | PC09SQ NSJ | Broadlink |
| 1071.json | LG | CQ18NA0 | UFOR11 |
| 1080.json | Hitachi | RAC-50HK1 | Broadlink |
| 1081.json | Hitachi | RAC-10EH1, RAC-18EH1, RAS-10EH1, RAS-10EH3, RAS-18EH1 | Broadlink |
| 1082.json | Hitachi | RAS-25YHA, RAS-35YHA | Broadlink |
| 1083.json | LG | RAS-32CNH2 | Broadlink |
| 1084.json | Hitachi | RAS-DX18HDK, RAK-35RPC | Broadlink |
| 1085.json | Hitachi | RPA24B3BL | Broadlink |
| 1086.json | Hitachi | RAC-28NK1, RAC-36NK1 | Broadlink |
| 1087.json | Hitachi | RAS-E25YHAB, RAS-E35YHAB, RAS-E50YHAB | Broadlink |
| 1088.json | Hitachi | RAF-25REX, RAF-35REX, RAF-50REX | Broadlink |
| 1089.json | Hitachi | RAK-35RXE | Broadlink |
| 1090.json | Hitachi | RAK-50RPE | Broadlink |
| 1091.json | Hitachi | HSPE2700FCINV, HSPE3200FCINV, HSPE5400FCINV, HSPE6400FCINV | Broadlink |
| 1092.json | Hitachi | RAS-E14HB | Broadlink |
| 1093.json | Hitachi | RMC324EAD | Broadlink |
| 1100.json | Daikin | FTXS25CVMB, FTXS35CVMB, FTXS60BVMB, FVXS25BVMB | Broadlink |
| 1101.json | Daikin | FTXS20LVMA, FTXS25LVMA, FTXS35LVMA, FTXS46LVMA, FTXS50LVMA, FTXS60LVMA, FTXS71LVMA, FTXS85LVMA, FTXS95LVMA, FVXS50FV1B, FTXL35J2V1B, FTXM25UVMA, FTXM35UVMA, FTXD25DVMA, FTXS35G2V1B, FTXM71UVMA, FTM09PV2S, FTXM35QVMA | Broadlink |
| 1102.json | Daikin | FTV20AXV14 | Broadlink |
| 1103.json | Daikin | Unknown | Broadlink |
| 1104.json | Daikin | TF25DVM | Broadlink |
| 1105.json | Dalkin | FTX12NMVJU | Broadlink |
| 1106.json | Daikin | ATX20KV1B, ATX25KV1B, ATX35KV1B | Broadlink |
| 1107.json | Daikin | FTX25JAV1NB | Broadlink |
| 1108.json | Daikin | FTXG25EV1BS, FTXG35EV1BS, FTXG35EV1BW, FTXV25WVMA | Broadlink |
| 1109.json | Daikin | BRC4C158 | Broadlink |
| 1110.json | Daikin | FTC15NV14, FTC20NV14, FTC25NV14, FTC35NV14 | Broadlink |
| 1111.json | Daikin | FTE09NV25 | Broadlink |
| 1112.json | Daikin | ATKC09TV2S, FTKQ12TV2S | Broadlink |
| 1113.json | Daikin | FTXV35AV1B | Broadlink |
| 1114.json | Daikin | FTXM35UVMZ | Broadlink |
| 1115.json | Daikin | ftxb-c | Broadlink |
| 1116.json | Daikin | FCQ100KAVEA | Broadlink |
| 1117.json | Daikin | DTXF35TVMA, FTX18UVJU, FTX24UVJU | Broadlink |
| 1118.json | Daikin | ARC452A21, FTXS09LVJU, FTXS12LVJU, FTXS15LVJU, FTXS18LVJU, FTXS24LVJU | Broadlink |
| 1119.json | Daikin | FTXS60FVMA | Broadlink |
| 1120.json | Mitsubishi Electric | MSZ-GL25VGD, MSZ-GL35VGD, MSZ-GL42VGD, MSZ-GL50VGD, MSZ-GL60VGD, MSZ-GL71VGD, MSZ-GL80VGD | Broadlink |
| 1121.json | Mitsubishi Electric | MSZ-GA35VA | Broadlink |
| 1122.json | Mitsubishi | MSZ-AP50VGKD, MSZ-AP60VGKD | Broadlink |
| 1123.json | Mitsubishi Electric | SRK25ZSX-SRC25ZSX | Broadlink |
| 1124.json | Mitsubishi | MSZ-SF25VE3, MSZ-SF35VE3, MSZ-SF42VE3, MSZ-SF50VE3, MSZ-AP15VGD, MSZ-AP20VG, MSZ-AP20VGD, MSZ-AP25VGD, MSZ-AP60VGD2, MSZ-AP60VGKD2, MSZ-AP71VGD2, MSZ-AP71VGKD2, MSZ-AP80VGD2, MSZ-AP80VGKD2 | Broadlink |
| 1125.json | Mitsubishi Electric | MLZ-KP25VF, MLZ-KP35VF, MLZ-KP50VF | Broadlink |
| 1126.json | Mitsubishi Electric | MSX09-NV II, MSH-07RV, MSH-12RV, MS-24RV | Broadlink |
| 1127.json | Mitsubishi Electric | MSZ-HJ25VA | Broadlink |
| 1128.json | Mitsubishi Electric | MSZ-HJ25VA, MSZ-HJ35VA | Broadlink |
| 1129.json | Mitsubishi Electric  | MSZ-GE22VA, MSZ-EF12NAW | Broadlink |
| 1130.json | Mitsubishi Electric | MS-SGD18VC | Broadlink |
| 1131.json | Mitsubishi Electric | PAR-FL32MA | Broadlink |
| 1132.json | Mitsubishi Electric | MSC-A12YV | Broadlink |
| 1133.json | Mitsubishi Electric Starmex | MSXY-FN10VE, MSXY-FN07VE, MSXY-FN13VE, MSXY-FN18VE | Broadlink |
| 1134.json | Mitsubishi Electric | MG-GN18VF, MS-GN18VF, MS-GN13VF | Broadlink |
| 1135.json | Mitsubishi | MSZ-GE60VAD, MSZ-GE71VAD, MSZ-GE80VAD | Broadlink |
| 1136.json | Mitsubishi Electric | MSXY-FP10VG, MSXY-FP13VG, MSXY-FP18VG | Broadlink |
| 1137.json | Mitsubishi Electric | MSZ-HR35VF (remote RH18A 903AL), MSZ-HR50VF, RH18A 948CL (Remote) | Broadlink |
| 1138.json | Mitsubishi Electric | Remote KM09D/166901 | Broadlink |
| 1139.json | Mitsubishi | MLZ-KP09NA2, MLZ-KP18NA2 | Broadlink |
| 1140.json | Actron | Unknown | Broadlink |
| 1141.json | Mitsubishi Electric | MSZ-HR35VF (remote RH18A 247BL) | Broadlink |
| 1142.json | Mitsubishi Electric | MSZ-WR24NA, MSZ-HM18NA-U1, MSZ-HM24NA-U1, MSZ-WR24NA-U1, MUZ-HM18NA, MUZ-HM24NA, NTXWMT18A112AA, NTXWMT24A112AA, NTXSMT18A112AB, NTXSMT24A112AA | Broadlink |
| 1143.json | Mitsubishi Electric | MSXY-FN18VE | UFOR11 |
| 1160.json | Carrier | Unknown | Broadlink |
| 1161.json | Carrier | 40GKX-024RB | Broadlink |
| 1162.json | Carrier | 42TVGS024-703 | Broadlink |
| 1163.json | Carrier | 40MAQB12B--3, 40MAQB18B--3 | Broadlink |
| 1164.json | Carrier | 42LUVH025N-1 | Broadlink |
| 1165.json | Carrier | 42P250HX, 53P250HX | Broadlink |
| 1166.json | Carrier | CS-A121N | Broadlink |
| 1180.json | Gree | GWH12-KF-K3DNA5G-I | Broadlink |
| 1181.json | Gree | Unknown | Broadlink |
| 1182.json | Gree | GMV-R45G/NaB-K | Broadlink |
| 1183.json | Gree | Gree Smart inverter models. WiFi off. Health on. Swing modes: [swing]_[led] | Broadlink |
| 1184.json | Gree | GWH09KF, GC-EAF09HR | Broadlink |
| 1185.json | Gree | KFR-50LW, YAP1F2 | Broadlink |
| 1186.json | Gree | GWH18ACD-D3DNA 1M | Broadlink |
| 1187.json | Gree | Unknown model | Broadlink |
| 1188.json | Gree | VIR18HP230V1AH | Broadlink |
| 1189.json | Gree | Gree YAY1F1 Remote | Broadlink |
| 1190.json | Gree | Y812A, KFR-25G, NaJ31-K | Broadlink |
| 1191.json | Gree | GMV5 GMV-ND45T/A-T | Broadlink |
| 1200.json | Tosot | T09H-SJ | Broadlink |
| 1220.json | Sungold | Unknown | Broadlink |
| 1240.json | Consul | Unknown | Broadlink |
| 1241.json | Consul | CBV12CBBNA, CBY12DBBNA | Broadlink |
| 1260.json | Toshiba | RAS-13NKV-E / RAS-13NAV-E, RAS-13NKV-A / RAS-13NAV-A, RAS-16NKV-E / RAS-16NAV-E, RAS-16NKV-A / RAS-16NAV-A, RAS-M10SKV-E | Broadlink |
| 1261.json |  Toshiba | WH-TA05NE, WH-TA11EJ | Broadlink |
| 1262.json | Toshiba | RAC-PD0812CRRU, RAC-PD1013CWRU, RAC-PD1213CWRU, RAC-PD1414CWRU | Broadlink |
| 1263.json | Toshiba | RAS-B07J2KVSG-E, RAS-B10J2KVSG-E, RAS-B13J2KVSG-E, RAS-B10SKVP-E, RAS-B07J2KVG-E | Broadlink |
| 1264.json | Toshiba | RAS-13SKVR-A | Broadlink |
| 1265.json | Toshiba | RAS-25SKVP2-ND, RAS-35SKVP2-ND | Broadlink |
| 1266.json | Toshiba | RAS-M10PKVP-E, RAS-M13PKVP-E, RAS-M16PKVP-E, RAS-M18PKVP-E, RAS-M10PKVP-ND, RAS-M13PKVP-ND, RAS-M16PKVP-ND, RAS-M18PKVP-ND, RAS-07PKVP-E, RAS-10PKVP-E, RAS-13PKVP-E, RAS-16PKVP-E, RAS-18PKVP-E, WH-H06JE (Remote) | ZHA |
| 1280.json | Fujitsu | AR-RBE1E | Broadlink |
| 1281.json | Fujitsu | Unknown | Broadlink |
| 1282.json | Fujitsu | AR-JW11 | Broadlink |
| 1283.json | Fujitsu | AR-AB5 | Broadlink |
| 1284.json | Fujitsu | AR-REG1U | Broadlink |
| 1285.json | Fujitsu | AR-RCE1E, AR-REG1U with AGU9RLF, AR-PZ2 | Broadlink |
| 1286.json | Fujitsu | AR-JE5 | Broadlink |
| 1287.json | Fujitsu | ASYG-LMCE, AR-REB1E, AR-REM7E, AR-REW2E, AR-REW3E | Broadlink |
| 1288.json | Fujitsu | AR-AB8 | Broadlink |
| 1289.json | Fujitsu | ASYG18LF, AR-RY12, AR-REW1E, AR-REW1U | Broadlink |
| 1290.json | Fujitsu | AR-RFL7J | Broadlink |
| 1291.json | Fujitsu | AR-REF1E | Broadlink |
| 1292.json | Fujitsu | ASYG18LF, AR-RY12 | Broadlink |
| 1293.json | Fujitsu | ASYG07LM, ASYG09LM, AR-REB1E | Broadlink |
| 1294.json | Fujitsu | AR-RY4 | Broadlink |
| 1295.json | Fujitsu | AR-REG1U, ASMG18CMCA | Broadlink |
| 1296.json | Fujitsu | AR-RY4 | Broadlink |
| 1297.json | Fujitsu | AR-RY13 | Broadlink |
| 1298.json | Fujitsu | ASTG18LVCB | Broadlink |
| 1299.json | Fujitsu | AR-JE4 | Broadlink |
| 1300.json | Sharp | AY-B22DM | Broadlink |
| 1301.json | Sharp | AY-X13BE | Broadlink |
| 1302.json | Sharp | AY-XP30EJ | Broadlink |
| 1320.json | Haier | Unknown | Broadlink |
| 1321.json | Haier | Top-Tech 14 | Broadlink |
| 1322.json | Haier | HSU-09HPL03/R03 | Broadlink |
| 1340.json | Tadiran | Unknown | Broadlink |
| 1341.json | Tadiran | TAC490 | Broadlink |
| 1342.json | Tadiran | Tadiran-10i/15i/inv220a | Broadlink |
| 1343.json | Tadiran | Alpha Series | Broadlink |
| 1344.json | Tadiran | Remote Control YB1FA, Tadiran Inverter | Broadlink |
| 1345.json | Tadiran | TAC 297 | Broadlink |
| 1346.json | Tadiran | TAC 297H V3.2 | Broadlink |
| 1347.json | Tadiran | WK-CU-0903 (Remote), Tadiran Spirit | Broadlink |
| 1360.json | Springer | Split Hi Wall Maxiflex | Broadlink |
| 1380.json | Midea | Unknown | Broadlink |
| 1381.json | Midea | Unknown | Broadlink |
| 1382.json | Midea | MSY-12HRDN1 | Broadlink |
| 1383.json | Midea | KFR-35G | Broadlink |
| 1384.json | Midea | MSMACU-18HRFN1-QRD0GW | Broadlink |
| 1385.json | Midea | R11HG/E | Broadlink |
| 1386.json | Midea | KFR-32GW | Broadlink |
| 1387.json | Midea | RG70E/BGEF (Remote) | Broadlink |
| 1388.json | Midea | 42MAQA09S5 | Broadlink |
| 1389.json | Midea | MAP05R1WWT | Broadlink |
| 1390.json | Midea | RG52C1/BGE (Remote) | Broadlink |
| 1391.json | Midea | RG58E3/BGEF | Broadlink |
| 1392.json | Midea | MPD-12CRN7 | Broadlink |
| 1393.json | Midea | MPPHB-09CRN7-QB6-N | Broadlink |
| 1394.json | Midea | RG70C/BGEF (Remote), Samsung ARXXTSHQBURN, Qlima SJ-A 2522, Grundig GIN120, BGH BSE23CNS, Electrolux EXP12HN1WI, Toshiba RAS-12U2KH3S-EE, Kolin KSM-IW10-AE, Zanussi ZACS/I-09 HS/N1 | Broadlink |
| 1395.json | Midea | RG57A6/BGEF (Remote), MSAB-07HRN8-C (RG10B(B)/BGEF remote) | Broadlink |
| 1396.json | Midea | MI2-56GDN1 | Broadlink |
| 1397.json | Midea | RG51G5/CEU1 | Broadlink |
| 1400.json | Samsung | Unknown | Broadlink |
| 1401.json | Samsung | AR**HSF/JFS** | Broadlink |
| 1402.json | Samsung | AR**TSHGAWK | Broadlink |
| 1403.json | Samsung | AR**TXHZ*** | Broadlink |
| 1404.json | Samsung | AR**TSHZ**** | Broadlink |
| 1405.json | Samsung | AR**TSHQBURN | Broadlink |
| 1406.json | Samsung | AQV12PWD | Xiaomi |
| 1407.json | Samsung | AR**NXWS*** | Broadlink |
| 1408.json | Samsung | AR18HSFSAWKNEU Ver.01 | Broadlink |
| 1409.json | Samsung | AR12NXFPEWQN | Broadlink |
| 1410.json | Samsung | RG10A/BGEF (Remote), Senville SENA/09HF/IQ | Broadlink |
| 1411.json | Samsung | ARxxKSF | Broadlink |
| 1412.json | Samsung | AR18MQFRCWQNTV | Broadlink |
| 1413.json | Samsung | Unknown | Broadlink |
| 1420.json | Sintech | KFR-34GW | Broadlink |
| 1440.json | Akai | Unknown | Broadlink |
| 1441.json | Akai | TEM-26CHSAAK5, TEM-70CHSAAK5, TEM-26CHSAKA5, TEM-35CHSAKA, TEM-50CHSAKA, TEM-35CHSABH, TEM-35CHSF | Broadlink |
| 1460.json | Alliance | Unknown | Broadlink |
| 1480.json | Junkers | Excellence | Broadlink |
| 1481.json | Junkers | Excellence | Broadlink |
| 1500.json | Sanyo | Unknown | Broadlink |
| 1501.json | Sanyo | SAP-KR124EHEA | Broadlink |
| 1502.json | Sanyo | Old cooling-only unit (40-bit protocol) | Broadlink |
| 1520.json | Hisense | Unknown | Broadlink |
| 1521.json | Hisense | Unknown | Broadlink |
| 1522.json | Hisense | DGR11R2, DC35YD01G, DG11L1-12 | Broadlink |
| 1523.json | Hisense | RCH-RZY1-0 | Broadlink |
| 1524.json | Hisense | DG11J1-99 | Broadlink |
| 1540.json | Whirlpool | SPIS412L | Broadlink |
| 1542.json | Whirlpool | SPIS412L | Broadlink |
| 1543.json | Whirlpool | ISH-35XC3 (KK34A-1) | Broadlink |
| 1560.json | Tadiran | WIND 3P | Broadlink |
| 1580.json | Chigo | Unknown | Broadlink |
| 1581.json | Chigo | ZH/TY-01 | Broadlink |
| 1582.json | Chigo | ZH/TT-14 | Broadlink |
| 1600.json | Beko | BEVCA 120 | Broadlink |
| 1601.json | Beko | BPAK 120 | Broadlink |
| 1602.json | Beko | BXK 120 | Broadlink |
| 1603.json | Beko | BXEU 090 | Broadlink |
| 1604.json | Beko | BRVPG 120 | Broadlink |
| 1620.json | Tornado | Super - Inverter A, i, Inverter, Inverter A, Super Design, Super Plasma, Gold i, Multi ON-OFF, Multi Inverter, Super Gold i, Plasma Gold | Broadlink |
| 1621.json | Tornado | Super Legend 40 | Broadlink |
| 1622.json | Tornado | Master-22 X | Broadlink |
| 1623.json | Tornado | Inverter VRF | Broadlink |
| 1624.json | Tornado | Super Legend 40 | Broadlink |
| 1625.json | Tornado | Inverter VRF BOX | Broadlink |
| 1626.json | Tornado | MASTER-35 X 1PH | Broadlink |
| 1627.json | Tornado | MASTER-12A PLUS | Broadlink |
| 1640.json | FUJIKO | Unknown | Broadlink |
| 1660.json | ROYAL | 08HPN1T1 | Broadlink |
| 1661.json | ROYAL | RC-G25HN | Broadlink |
| 1680.json | Mitsubishi Heavy | SRK25ZJ-S1, SRK13CRV-S1 | Broadlink |
| 1681.json | Mitsubishi Heavy | SRK71ZK-S | Broadlink |
| 1682.json | Mitsubishi Heavy | SRKM25H, SRK40HBE, RKS502A502, RKS502A503 | Broadlink |
| 1683.json | Mitsubishi Heavy | DXK12ZMA-S | Broadlink |
| 1684.json | Mitsubishi Heavy Industries | DXK24ZRA | Broadlink |
| 1685.json | Mitsubishi Heavy | SRK50ZS-S, SRK-2824T | Broadlink |
| 1686.json | Mitsubishi Heavy | SRK20ZSA-W, SRK25ZSA-W, SRK35ZSA-W, SRK50ZSA-W | Broadlink |
| 1687.json | Mitsubishi Heavy | SRK35ZJX-S, SRK20ZJX-S | Broadlink |
| 1688.json | Mitsubishi Heavy | SRK25ZSP-W, SRK35ZSP-W, SRK45ZSP-W | Broadlink |
| 1689.json | Mitsubishi Heavy | DXK12ZSA-W | Broadlink |
| 1690.json | Mitsubishi Heavy | FDUM VF2 | Broadlink |
| 1691.json | Mitsubishi Heavy | SRK71ZRA-W | Broadlink |
| 1692.json | Mitsubishi Heavy | DXK12Z3-S, DXK09Z5-S, DXK15Z5-S | Broadlink |
| 1693.json | Mitsubishi Heavy | SRK71ZEA-S1 | Broadlink |
| 1700.json | Electrolux | EACS/I-HAT/N3 | Broadlink |
| 1701.json | Electrolux | EACS-HA | Broadlink |
| 1702.json | Electrolux | QI/QE09F, QI/QE09R, QI/QE12F, QI/QE12R, QI/QE18F, QI/QE18R, QI/QE22F, QI/QE22R, XI/XE09F, XI/XE09R, XI/XE12F, XI/XE12R, XI/XE18F, XI/XE18R, XI/XE22F, XI/XE22R | Broadlink |
| 1703.json | Electrolux | EXP26U758CW | Broadlink |
| 1704.json | Electrolux | EPI12LEIWI | Broadlink |
| 1705.json | Electrolux | EXP34U338W / YK-H/531E | ZHA |
| 1706.json | Electrolux | EXP35U538CW | Broadlink |
| 1720.json | Erisson | EC-S07T2 | Broadlink |
| 1740.json | Kelvinator | KSV25HRG | Broadlink |
| 1741.json | Kelvinator | KSV26CRC, KSV26HRC, KSV35CRC, KSV35HRC, KSV53HRC, KSV62HRC, KSV70CRC, KCV70HRC, KSV80HRC | Broadlink |
| 1760.json | Daitsu | DS12U-RV | Broadlink |
| 1761.json | Daitsu | DS-9KIDT | Broadlink |
| 1762.json | Daitsu | ASD9KI-DT | Broadlink |
| 1763.json | Daitsu | DOS12KIDB | Broadlink |
| 1764.json | Daitsu | DS-12KIDC(WD) | Broadlink |
| 1780.json | Trotec | YX1F6 | Broadlink |
| 1781.json | Trotec | YX1F | Broadlink |
| 1782.json | Trotec | RG57H3(B)/BGCEF-M, PAC 2100 X, PAC 2600 X | Broadlink |
| 1783.json | Trotec | PAC 3500 E | Broadlink |
| 1800.json | Ballu | YKR-K/002E | Broadlink |
| 1820.json | Riello | WSI XN, RAR-3U4 | Broadlink |
| 1832.json | Midea | Dreo DR-HAC001, Midea U-Shaped AC, MVP-30-HP-230-25, MVP-36-HP-230-25, EZPRO-24-HP-23016, EZPRO-12-HP-11516, Midea RG10F2(D2)/BGEFU1 (remote), Midea RG10B(B)/BGEF (remote), Midea/Dreo RG10B(K1)/BGEFU1 (remote) | Broadlink |
| 1840.json | Hualing | KFR-45GW/JNV, KFR-45G/JNV | Broadlink |
| 1850.json | Dahatsu | DMH-18 | ZHA |
| 1860.json | Simbio | Unknown | Broadlink |
| 1880.json | Saunier Duval | 1 | Broadlink |
| 1881.json | Hermann Saunier Duval | Genia Fan | Broadlink |
| 1900.json | TCL | TAC-12CHSD/XA21I | Broadlink |
| 1901.json | TCL | TAC-12CHSD/XA71IN | Broadlink |
| 1902.json | TCL | TAC-09CSA/KEI, TAC-12CSA/KEI, TAC-18CSA/KEI, TAC-22CSA/KEI | UFOR11 |
| 1920.json | Aokesi | Unknown | Broadlink |
| 1940.json | Electra | Unknown | Broadlink |
| 1941.json | Electra | Unknown | Broadlink |
| 1942.json | Electra | Electra Classic | Broadlink |
| 1943.json | Electra | Unknown | Broadlink |
| 1944.json | Electra | Electra Platinum Plus Inverter | Broadlink |
| 1945.json | Electra | Electra | Broadlink |
| 1946.json | Electra | RC-3 | Broadlink |
| 1947.json | Electra | Electra | Broadlink |
| 1948.json | Electra | Classic 10 | Broadlink |
| 1960.json | AUX | Unknown | Broadlink |
| 1961.json | AUX | AUX FREEDOM AUX-09FH | Broadlink |
| 1962.json | AUX | iClima ICI-09A | Broadlink |
| 1963.json | AUX | Kendal Split Inverter | Broadlink |
| 1964.json | AUX | HMASW-H09A4 | Broadlink |
| 1980.json | Fuji | Unknown | Broadlink |
| 2000.json | Aeronik | ASO-12IL, ASI-12IL | Broadlink |
| 2020.json | Ariston | A-IFWHxx-IGX | Broadlink |
| 2040.json | Pioneer | WYS018GMFI17RL, WYS009GMFI17RL, CB018GMFILCFHD, CB012GMFILCFHD | Broadlink |
| 2041.json | Pioneer | WT018GLFI19HLD | Broadlink |
| 2060.json | Dimplex | GDPAC12RC | Broadlink |
| 2080.json | Sendo | SND-18/IK | Broadlink |
| 2100.json | Mirage | Magnum Inverter 19 | Broadlink |
| 2120.json | Technibel | MPAF13A0R5IAA | Broadlink |
| 2140.json | Unionaire | Artify | Broadlink |
| 2160.json | Lennox | 2018, 2019 | Broadlink |
| 2161.json | Lennox | LNMTE026V2 | Broadlink |
| 2162.json | Lennox | LNINVE052, LNINVC052 | Broadlink |
| 2180.json | Hokkaido | LA09-DUAL H1 | Broadlink |
| 2200.json | IGC | RAK-12NH, RAK-18NH | Broadlink |
| 2220.json | Blueridge | RG57A4, BGEFU1 | Broadlink |
| 2240.json | DeLonghi | PAC N82ECO, PAC AN111 | Broadlink |
| 2241.json | DeLonghi | PAC EM77 | Broadlink |
| 2242.json | DeLonghi | PAC AN140HPEW | Broadlink |
| 2243.json | DeLonghi | DL3000 | Broadlink |
| 2244.json | DeLonghi | PAC AN112 | Broadlink |
| 2260.json | Profio | Unknown | Broadlink |
| 2280.json | Hantech | A018-12KR2 | Broadlink |
| 2281.json | Hantech | A016-09KR2/A | Broadlink |
| 2300.json | Zanussi | ZH/TT-02 | Broadlink |
| 2301.json | Zanussi | ZACS/I-07 HPF/A17/N1 | Broadlink |
| 2320.json | Whynter | ARC-08WB, ARC-10WB, ARC-126MD, ARC-126MDB, ARC-148MS | Broadlink |
| 2321.json | Whynter | ARC-12S, ARC-12SD, ARC-122DS, ARC-14S, ARC-141BG, ARC-143MX, ARC-101CW | Broadlink |
| 2322.json | Whynter | ARC-14S | Broadlink |
| 2340.json | Vortex | VOR-12C3/407 | Broadlink |
| 2360.json | Flouu | Unknown | Broadlink |
| 2380.json | BAXI | Unknow | Broadlink |
| 2400.json | Yamatsu | YAM-12KDA, AUS-07C53R013L24 | Broadlink |
| 2420.json | VS | Unknown | Broadlink |
| 2440.json | Vaillant | ClimaVair VAI 8-025 | Broadlink |
| 2460.json | FanWorld | FW6-3000 | Broadlink |
| 2480.json | Rotenso | Ukura, Maze (remote) | Broadlink |
| 2500.json | Endesa | DGR11 | Broadlink |
| 2520.json | Galanz | GZ-1002B-E3 | Broadlink |
| 2560.json | Mistral | MPAC15CY28 | Broadlink |
| 2580.json | KOREL | KSAL2-09DCEH | Broadlink |
| 2600.json | Equation | RCH-143 | Broadlink |
| 2620.json | Komeco | Unknown | Broadlink |
| 2640.json | Fisher | FPR-91DE4-R, FPR-121DE4-R, FPR-141DE4-R | Broadlink |
| 2641.json | Fisher | FSOAI-SU-90AE2 | Broadlink |
| 2642.json | Fisher | FSACME-XF18CIBN | Broadlink |
| 2660.json | Hyundai | HSE09PH5V | Broadlink |
| 2661.json | Hyundai | HY6INV | Broadlink |
| 2662.json | Hyndai | H-ARI22-09H | Broadlink |
| 2663.json | Hyundai | HR12XP5AS | Broadlink |
| 2664.json | Hyundai | HTAC XA71-I | Broadlink |
| 2680.json | Apton | AFC-100T | Broadlink |
| 2700.json | Kolin | RC-M7B1 (remote), KSA-D201, KSA-D252, KSA-D562, KSA-D912, KSA-D202, KSA-D322, KSA-D632, KSA-20D, KSA-D362, KSA-D682, KSA-25D, KSA-D452, KSA-D782 | Broadlink |
| 2720.json | AEG | AXP35U538CW | Broadlink |
| 2740.json | Bosch | 5000i, Midea RG10A(B2S)/BGEF (Remote) | Broadlink |
| 2760.json | Tristar | AC-5400 | Broadlink |
| 2780.json | Xiaomi | KFR-35G/F3C1 | Broadlink |
| 2800.json | ELGIN | HVQI18B2IA | Broadlink |
| 2801.json | ELGIN | HVQI12B2FB | Broadlink |
| 2820.json | Pearl | EXGC24FCBC1 | Broadlink |
| 2840.json | HTW | HTWS035IX21D2-R32-I | Broadlink |
| 2860.json | Senville | SENA/12HF/IZ | Broadlink |
| 2861.json | Senville (F-native, RG66A2/BGEFU1) | SENA/09HF/I, SENA/12HF/I, SENA/18HF/I, SENA/24HF/I | Broadlink |
| 2880.json | Bora | 18SRA-HE | Broadlink |
| 2900.json | Goodman | MSH123E21AXAA, MST183E20ACAA, RG57E1/BGEU1 (remote) | Broadlink |
| 2920.json | Best | BSTS18CNE2 | Broadlink |
| 2940.json | SAGA | SAGA-A-22(CH) | Broadlink |
| 2960.json | EcoAir | Split Type Wall Air Conditioner | Broadlink |
| 2980.json | Agratto | ECST12FR4-02, ECST19QFIR4-02 | Broadlink |
| 3000.json | Philco | Philco AC | Broadlink |
| 3001.json | Insignia | NS-AC06PWH1, NS-AC07PWH1, NS-AC08PWH1 | Broadlink |
| 3020.json | Klasse | DOZ-S06JT | Broadlink |
| 3040.json | Viessmann | Vitoclima 300-S | Broadlink |
| 3060.json | HappyTree | TAC-12CHSD/XA81 | Broadlink |
| 3080.json | Voltas | VOLTAS INV/AC 1.5T 183V MZJ3 3S | Broadlink |
| 3100.json | Cecotec | EnergySilence 12000 AirClima (05290) | Broadlink |
| 3101.json | Daikin | ATXS20G2V1B, ATXS25G2V1B, ATXS35G2V1B, ATXS42G2V1B, ATXS50G2V1B, FTXS20G2V1B, FTXS25G2V1B, FTXS35G2V1B, FTXS42G2V1B, FTXS50G2V1B | Broadlink |
| 3102.json | Daikin | FWT02GATNMV1, FWT03GATNMV1, FWT04GATNMV1, FWT05GATNMV1, FWT06GATNMV1 | Broadlink |
| 3103.json | Daikin | FTXS35CAVMB | Broadlink |
| 3120.json | Cooper & Hunter | Unknown | Broadlink |
| 3140.json | Argo | Ulisse13 | Broadlink |
| 3160.json | AquaThermal | LM AURI-12 | Broadlink |
| 3180.json | Devanti | WAC-05C-WH | Broadlink |
| 3200.json | Friedrich | CP12G10B | Broadlink |
| 3220.json | Mundoclima | MUPR-09-H9A, MUPR-12-H9A, MUPR-18-H9A, MUPR-24-H9A, MUPR-09-H5A, MUPR-12-H5A, MUPR-18-H5A, MUPR-24-H5A | Broadlink |
| 3240.json | Casper | SC-09FS32 | Broadlink |
| 3241.json | Casper | GC-09IS35, Daikin FTKB35WMVMV | Broadlink |
| 3260.json | ChangHong | KFR-35GW/DHR(W1-H)+2 | Xiaomi |
| 3280.json | Sigma | SGS32H13NE | Broadlink |
| 3300.json | PARKAIR | DI-A | Broadlink |
| 3320.json | Chunlan | KFR-25GW/VW (CH-9) | Broadlink |
| 3340.json | Wide | WDS12ECO | Broadlink |
| 3360.json | Kaden | KS09, KS12, KS18, KS24, KS28 | Broadlink |
| 3380.json | Zephir | DualSplit | Broadlink |
| 3400.json | Black + Decker | 810900349A, BPACT14WT | Broadlink |
| 3420.json | FlinQ | FQC8151 | Broadlink |
| 3440.json | Winia | WRW07CSW, WRW11CSW | Broadlink |
| 3460.json | Danby | Unknown model | Broadlink |
| 3480.json | Hommer | AKIRA GAN/GAG-A128 VL | Broadlink |
| 3500.json | Friedrich | AKB73756218, AKB73756215, AKB73756214, AKB73756213, CP05G10A, CP05G10B, CP12G10B, CP15G10A, CP15G30A, CP24G30B, EP08G11A, EP08G11B, EP12G33A, EP12G33B | Broadlink |
| 3520.json | Elco | Classic | Broadlink |
| 3540.json | Mystery | MTH12CT-W3D2 | Broadlink |
| 3560.json | Trane | MAMHWUN18A1N0AA | Broadlink |
| 3580.json | Eurotools | KF-25 GW/XC, KF-25GW/XC, Eurotool KF-25 GW/XC, Eurotools KF-25 GW/XC | Broadlink |
| 3600.json | Riello | AARIA START | Broadlink |
| 3620.json | ECA | ECA | Broadlink |
| 3640.json | Olimpia Splendid | Unico (LCD remote, 11-byte IR protocol) | Broadlink |
| 3641.json | Olimpia Splendid | Unico Master (short 71-bit IR protocol) | Broadlink |
| 3660.json | Teco | Teco AC | Broadlink |
| 3680.json | Kaysun | RG10B(D)/BGEF (Remote), Samsung AR3500 Series | Broadlink |
| 3700.json | Fedders | FSF12TC1W | Broadlink |
| 4060.json | LG | G09LH | Xiaomi |
| 4100.json | Daikin | FTXS25CVMB, FTXS35CVMB, FTXS60BVMB, FVXS25BVMB | Xiaomi |
| 4124.json | Mitsubishi Electric | MSZ-SF25VE3, MSZ-SF35VE3, MSZ-SF42VE3, MSZ-SF50VE3, MSZ-AP20VG, MSZ-AP25VGD | Xiaomi |
| 4129.json | Mitsubishi Electric | DXK18Z1-S | Xiaomi |
| 4180.json | Gree | Unknown | Xiaomi |
| 4181.json | Gree | YB1FA | Xiaomi |
| 4285.json | Fujitsu | AR-RCE1E | Xiaomi |
| 4380.json | Midea | MCD-24HRN1-Q1 | Xiaomi |
| 4381.json | Midea | RG70C1/BGEF | Xiaomi |
| 4580.json | Chigo | Unknown | Xiaomi |
| 4581.json | Chigo | ZH/LW-03 | Xiaomi |
| 4800.json | TechnoLux | KFR-25GW/F | Xiaomi |
| 5120.json | Daikin | ARC433B51 | Broadlink |
| 5121.json | Daikin | FTKQ25SAVMV | Broadlink |
| 5122.json | Daikin | FWT02GATNMV1, FWT03GATNMV1, FWT04GATNMV1, FWT05GATNMV1, FWT06GATNMV1 | Broadlink |
| 5123.json | Daikin | ATXB25C2V1B, ATXB35C2V1B, ARC470A1 | Broadlink |
| 5124.json | Daikin | ATKC18TV2S | Broadlink |
| 5125.json | Daikin | ARC478A51 | Broadlink |
| 5126.json | Daikin | FTXF20D5V1B, FTXF25D5V1B, FTXF35D5V1B, FTXF42D5V1B, FTXF50WVMA | Broadlink |
| 5127.json | Daikin | ATXB50CV1B, GS02 (Remote) | Broadlink |
| 5140.json | Mitsubishi Electric | MSC-A12WV | Broadlink |
| 5520.json | Hisense | AS-07UR4SYDD815G | LOOKin |
| 6666.json | Vaillant | ClimaVair VAI 8-035 | ESPHome |
| 6667.json | Fujitsu | AR-REG1U, ASMG18CMCA | Broadlink |
| 6668.json | Mitsubishi Electric | Remote SG15H | Broadlink |
| 6686.json | Mitsubishi Heavy | SRK20ZSA-W, SRK25ZSA-W, SRK35ZSA-W, SRK50ZSA-W, SRK35ZS-W | UFOR11 |
| 6687.json | Fujitsu | ASYG18LF, AR-RY12 | UFOR11 |
| 7032.json | Panasonic | A75C428 (Remote) (Not Tested), A75C443 (Remote), A75C559 (Remote) (Not Tested), A75C598 (Remote) (Not Tested) | ESPHome |
| 7062.json | LG | P12RK | ESPHome |
| 7065.json | LG | LG080EC, LG100EC, LG150EC, LG200EC | ESPHome |
| 7100.json | Daikin | FWT-GT | ESPHome |
| 7124.json | Mitsubishi | MSZ-SF25VE3, MSZ-SF35VE3, MSZ-SF42VE3, MSZ-SF50VE3, MSZ-AP20VG, MSZ-AP25VGD | ESPHome |
| 7260.json | Toshiba | RAS-18NKV-E / RAS-18NAV-E | ESPHome |
| 7285.json | Fujitsu | AR-RCE1E, AR-RCG1J (Remote) | ESPHome |
| 7286.json | Fujitsu | AR-DB1 | ESPHome |
| 7290.json | FUJITSU | AR-JE8 | ESPHome |
| 7300.json | SHARP | AH-AP9GMY | ESPHome |
| 7386.json | Midea | KFR-32GW | ESPHome |
| 7401.json | Yamato | M-HW12, ACiQ-09FM-HH-MD, ACiQ-12FM-HH-MD | ESPHome |
| 7523.json | Hisense | DGR11R2 | ESPHome |
| 7740.json | Kelvinator | KSV25HWH | ESPHome |
| 7741.json | Family | 12WIFI | Broadlink |
| 8200.json | Mitsubishi Electric | MSZ-HR25VF, MSZ-HR35VF | Broadlink |
| 8201.json | Mitsubishi Electric | MSY-GE13VA, MSY-GE15VA, MSY-GE15VE | Broadlink |
| 8202.json | Haier | HSU12Xc7-W, 2XC7-G | Broadlink |
| 8203.json | Electrolux | EACM-10 HR/N3 | Broadlink |
| 8204.json | Electrolux | EXP34U338HW | Broadlink |
| 8205.json | Cooper & Hunter | CH-S07XN7T, CH-S09XN7T, CH-S12XN7T, CH-S18XN7T, CH-S24XN7T, CH-S30XN7T, YAP1F | Broadlink |
| 8206.json | Silvercrest | SMK 7000 B2 | Broadlink |
| 8207.json | Electrolux | YAR1FB1 | ZHA |
| 8208.json | Fujitsu General | AR-AB10 | Broadlink |
| 8209.json | Mitsubishi Electric | MSZ-AP25VDG2, MSZ-AP25VDKG2, MSZ-AP35VDG2, MSZ-AP35VDKG2, MSZ-AP42VDG2, MSZ-AP42VDKG2, MSZ-AP50VDG2, MSZ-AP50VDKG2 | Broadlink |
| 8210.json | Mitsubishi Electric | MSZ-FH Remote SG15C | Broadlink |
| 8211.json | Midea | RG10B(D1)/BGEFU1 (Remote) | Broadlink |
| 8212.json | Beko | BPEU 120 | Broadlink |
| 8213.json | DeLonghi | PAC EM93 Silent | Broadlink |
| 8214.json | Mitsubishi Electric | MSZ-GA25VA, MSZ-GA35VA | Broadlink |
| 8215.json | Fujitsu | Unknown | Broadlink |
| 8216.json | Fujitsu | AR-REW1E | Broadlink |
| 8700.json | Kolin | KAG-145RSINV | ESPHome |
| 8701.json | Trane | MAMHWUN18A1N0AA | Broadlink |
| 8720.json | Viomi | KF-26GW/Y4PF5-A5 | ESPHome |
| 9021.json | Galletti | WI12H, AYWI12H | Broadlink |
| 9028.json | Daikin | FTV28PV1L9, FTV28PV1L9-3WM-G1 | Broadlink |
| 9180.json | Fujitsu | ASTG18KMTC, ASTG22KMTC, ASTG24KMTC | Broadlink |
| 9260.json | Toshiba | RAS-13NKV-E / RAS-13NAV-E, RAS-13NKV-A / RAS-13NAV-A, RAS-16NKV-E / RAS-16NAV-E, RAS-16NKV-A / RAS-16NAV-A, RAS-M10SKV-E | UFOR11 |
| 9300.json | AEG | AXP26U338BW | MQTT |
| 9301.json | AirNova | Unknown | Broadlink |
| 9302.json | Bosch | EHP6.0AA | Broadlink |
| 9303.json | Carrier | 42PQM009S | Broadlink |
| 9304.json | Daikin | ARC466A41 (Remote), CTKM20RVMA, CTKM25RVM4, CTKM25RVMA, CTKM25RVMV, CTKM25VVMG, CTKM35RVM4, CTKM35RVMA, CTKM35RVMV, CTKM35VVMG, CTKM46RVMA, CTKM50VVMG, CTKP25VVMG, CTKP35VVMG, CTKP50VVMG | Broadlink |
| 9305.json | Daikin | ARC476A2 (Remote) | MQTT |
| 9306.json | Daikin | ARC478A102 (Remote) | MQTT |
| 9307.json | Daikin | BRC4C105 (Remote) | MQTT |
| 9308.json | Daikin | BRC4L101 (Remote) | MQTT |
| 9309.json | Daikin | FT25DVM | Broadlink |
| 9310.json | Daikin | FTKQ, ARC486A52 (Remote) | Broadlink |
| 9311.json | Daikin | FTKZ50UV16U4, RB2CA1 (Remote) | Broadlink |
| 9312.json | Daikin | FTXS25DVMW | Broadlink |
| 9313.json | Danby | DPAC120068 | Broadlink |
| 9314.json | Della | 014-APAC-14 | Broadlink |
| 9315.json | Electra | Unknown | Broadlink |
| 9316.json | Fujitsu | AR-REF3E (Remote) | Broadlink |
| 9317.json | General Climate | Unknown | Broadlink |
| 9318.json | Generic | DG11E1 (Remote) | Broadlink |
| 9319.json | Gree | YB1F2, Aeronik ASI HS5 | Broadlink |
| 9320.json | Gree | YV0FB5 | Broadlink |
| 9321.json | Hisense | Apple Pie Mini | Broadlink |
| 9322.json | Hisense | DH AS-12UR4SYDDH | MQTT |
| 9323.json | Hisense | HAC18JDN | Broadlink |
| 9324.json | Hitachi | RAS-22HD | Broadlink |
| 9325.json | Hitachi | Unknown | Broadlink |
| 9326.json | Hwarin | HG0220E20A (Remote) | ESPHome |
| 9327.json | Hwarin | HG0220E21A (Remote) | ESPHome |
| 9328.json | LG | LT1430CNR | Broadlink |
| 9329.json | MAXE | RC-04 (Remote) | MQTT |
| 9330.json | MAXE | RC-05 (Remote) | MQTT |
| 9331.json | Mitsubishi Electric | MSY-GM18VA, MSY-GE10VA, MSY-GH13VA | MQTT |
| 9332.json | Mitsubishi Electric | MSZ-FH35VE2 | Broadlink |
| 9333.json | Mitsubishi Electric | MSZ-FS06NA, MSZ-FS09NA, MSZ-FS12NA, MSZ-FS15NA, MSZ-FS18NA | Broadlink |
| 9334.json | Mitsubishi Electric | MSZ-WN35VA | MQTT |
| 9335.json | Panasonic | A75C3190 (Remote) | MQTT |
| 9336.json | Panasonic | S-100PK2E5B | Broadlink |
| 9337.json | Samsung | AM018TNVDCH | Broadlink |
| 9338.json | Samsung | AQV12VBCN | Broadlink |
| 9339.json | Sanyo | SAP-KM97GHS5A | Broadlink |
| 9340.json | Sanyo | WL-9S0 (Remote) | Broadlink |
| 9341.json | Shinwoo | SFC1-S2.5K, SFC1-S3K, SFC1-S3.5K, SFC1-S4KH, SFC1-S4.5KH | Broadlink |
| 9342.json | Tornado | Unknown | Broadlink |
| 9343.json | Toshiba | WH-RA05JJ (Remote) | MQTT |
| 9344.json | Noblex | NBX32H18N | Broadlink |
| 9345.json | BGH | Smart Control HPA-4911, Hisense (Argentina), Tadiran (Argentina) | Broadlink |
