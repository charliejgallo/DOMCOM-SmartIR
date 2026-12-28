# Devices taken from copies of SmartIR

People have added their devices to their own copies (forks) of SmartIR, or proposed them in pull requests that were closed without being merged, and those files never reached the original project. These 57 come from there, all of them from repositories published under the MIT licence. Thanks to their authors.

They were checked on a computer, not on the devices, except for what each author reports. For that check, the readable format was adapted to this integration and the damaged captures were taken out: signals cut short, shifted by a bit, or with the code of another temperature. No signal was changed or made up. **When a temperature is missing, SmartIR sends the closest one that exists**, so in those files a degree may not match exactly; the last column says how many codes were taken out.

| Number here | Manufacturer | Models | Author | Original file | Codes taken out |
|---|---|---|---|---|---|
| climate/9300 | AEG | AXP26U338BW | KirovAir | [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR/blob/f89956bf7769cba7ed465f1dab2fa826a433e6fd/codes/climate/2721.json) ([pull request](https://github.com/smartHomeHub/SmartIR/pull/1558)) |  |
| climate/9301 | AirNova | Unknown | aronnebrivio | [aronnebrivio/homeassistant-config](https://github.com/aronnebrivio/homeassistant-config/blob/cd878b6248a38629ab6186bb3e4587200ca8cebc/custom_components/smartir/codes/climate/7000.json) |  |
| climate/9302 | Bosch | EHP6.0AA | opnordahl | [opnordahl/SmartIR](https://github.com/opnordahl/SmartIR/blob/d3adcdfea80fdbbf704d18cc8d361c21a6bc86a0/codes/climate/2741.json) |  |
| climate/9303 | Carrier | 42PQM009S | ildeser | [ildeser/SmartIR](https://github.com/ildeser/SmartIR/blob/2baac732cd88bc5011d983eb168f5bfe21aa26d1/codes/climate/1164.json) | 3 of 320 |
| climate/9304 | Daikin | ARC466A41 (Remote), CTKM20RVMA, CTKM25RVM4, CTKM25RVMA and 11 more | expipiplus1 | [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR/blob/0dfa8163c5f48629bac597fe58157cee036cd718/codes/climate/1119.json) ([pull request](https://github.com/smartHomeHub/SmartIR/pull/1021)) | 50 of 407 |
| climate/9305 | Daikin | ARC476A2 (Remote) | Reonlee | [reonlee8355/SmartIR](https://github.com/reonlee8355/SmartIR/blob/b20a3197635423433deac7442f803ce3f3d7ab23/tools/daikin_arc476a2/8476.json) |  |
| climate/9306 | Daikin | ARC478A102 (Remote) | Reonlee | [reonlee8355/SmartIR](https://github.com/reonlee8355/SmartIR/blob/db9d62d5908a7af26de523ce5fa678e70eab1f21/tools/daikin_arc478a102/8481.json) |  |
| climate/9307 | Daikin | BRC4C105 (Remote) | Reonlee | [reonlee8355/SmartIR](https://github.com/reonlee8355/SmartIR/blob/db9d62d5908a7af26de523ce5fa678e70eab1f21/tools/daikin_brc4c105/8478.json) |  |
| climate/9308 | Daikin | BRC4L101 (Remote) | Reonlee | [reonlee8355/SmartIR](https://github.com/reonlee8355/SmartIR/blob/60c7724cbbe3c72e2d9cc0bb24d6ba3adc85a264/tools/daikin_brc4l101/8477.json) |  |
| climate/9309 | Daikin | FT25DVM | irvinlim | [irvinlim/SmartIR](https://github.com/irvinlim/SmartIR/blob/519f0e7469cb278bc92ff099348ab45562de6c65/codes/climate/1104.json) | 2 of 316 |
| climate/9310 | Daikin | FTKQ, ARC486A52 (Remote) | srakrn | [srakrn/SmartIR](https://github.com/srakrn/SmartIR/blob/766f7b061f2924e643f083cf1f4adb8e5d006a5a/codes/climate/1144.json) | 4 of 211 |
| climate/9311 | Daikin | FTKZ50UV16U4, RB2CA1 (Remote) | adityasanehi | [adityasanehi/SmartIR](https://github.com/adityasanehi/SmartIR/blob/7f9e1a3ad54370c8a481dc27dac9bd4ac718fc9a/codes/climate/9001.json) |  |
| climate/9312 | Daikin | FTXS25DVMW | abonforti | [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR/blob/c6ca49b4c0db49f5f84b48844c2f500f36162f56/codes/climate/1114.json) ([pull request](https://github.com/smartHomeHub/SmartIR/pull/708)) | 1 of 116 |
| climate/9313 | Danby | DPAC120068 | yatahaze | [yatahaze/SmartIR](https://github.com/yatahaze/SmartIR/blob/a80d9cc8b05ba9c733d300a5f05ec62a3bcc0d7b/codes/climate/5550.json) |  |
| climate/9314 | Della | 014-APAC-14 | spikked27 | [spikked27/SmartIR](https://github.com/spikked27/SmartIR/blob/9ea1631a8e4af3ea10036ca28b14f129667bc391/codes/climate/2788.json) | 73 of 566 |
| climate/9315 | Electra | Unknown | myakove | [myakove/SmartIR](https://github.com/myakove/SmartIR/blob/23eafc3f48cc18353ad642bd76b5a5e0922ff68d/custom_components/smartir/codes/climate/9002.json) |  |
| climate/9316 | Fujitsu | AR-REF3E (Remote) | superman32432432 | [Sebcul/Broadlink-IR-Thermostat](https://github.com/Sebcul/Broadlink-IR-Thermostat/blob/da0ae6306541812e96000b5e390dbf13563ac7b7/codes/999999.json) | 3 of 196 |
| climate/9317 | General Climate | Unknown | AlexMKX | [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR/blob/1b5135078324982c54e60bd4b84dd45c17c9d0cb/codes/climate/1099.json) ([pull request](https://github.com/smartHomeHub/SmartIR/pull/763)) | 27 of 182 |
| climate/9318 | Generic | DG11E1 (Remote) | MattiaFochesato | [MattiaFochesato/SmartIR](https://github.com/MattiaFochesato/SmartIR/blob/34e0c438c00d57c493989aca2b02a27d4cba5add/codes/climate/1999.json) |  |
| climate/9319 | Gree | YB1F2, Aeronik ASI HS5 | DmGolovchenko | [marsh4200/ar_smart_ir](https://github.com/marsh4200/ar_smart_ir/blob/0df1000028539e2a0feff889a30ad8b74f406a22/custom_components/ar_smart_ir/codes/climate/1189.json) |  |
| climate/9320 | Gree | YV0FB5 | jyz0501 | [jyz0501/SmartIR](https://github.com/jyz0501/SmartIR/blob/1623823f74616a63f5d84e1a0175773ed5fac6b2/codes/climate/1183.json) | 4 of 80 |
| climate/9321 | Hisense | Apple Pie Mini | tiziano3b | [tiziano3b/SmartIR](https://github.com/tiziano3b/SmartIR/blob/ce45dc670395fa3667495b845c3db909e128851d/codes/climate/1523.json) |  |
| climate/9322 | Hisense | DH AS-12UR4SYDDH | Tino15 | [Tino15/SmartIR-Personal](https://github.com/Tino15/SmartIR-Personal/blob/6b8627f8b5d1ed7abee7af8d9f06a4bb7270eba6/codes/climate/9000.json) | 3 of 357 |
| climate/9323 | Hisense | HAC18JDN | zephyrx47 | [zephyrx47/SmartIR](https://github.com/zephyrx47/SmartIR/blob/282d4b1d3060492ee6c1112e9fdb88053addb136/codes/climate/9999.json) | 1 of 209 |
| climate/9324 | Hitachi | RAS-22HD | mjj2000 | [mjj2000/SmartIR](https://github.com/mjj2000/SmartIR/blob/ada4bd7ef315569208adcafd7790f4e7e85e0a3e/codes/climate/1093.json) | 16 of 183 |
| climate/9325 | Hitachi | Unknown | seng96 | [seng96/SmartIR](https://github.com/seng96/SmartIR/blob/5ef5d515c2e68ea1f3582b70b6d2784127eae916/codes/climate/218.json) | 1 of 143 |
| climate/9326 | Hwarin | HG0220E20A (Remote) | kevincua-umbocv | [kevincua-umbocv/SmartIR](https://github.com/kevincua-umbocv/SmartIR/blob/a9b48d3006a5506738d359146d124c03f8e87a9e/codes/climate/9094.json) |  |
| climate/9327 | Hwarin | HG0220E21A (Remote) | kevincua-umbocv | [kevincua-umbocv/SmartIR](https://github.com/kevincua-umbocv/SmartIR/blob/00d484c2ad5480c04995921d2a597a33142f7f47/codes/climate/9092.json) | 14 of 901 |
| climate/9328 | LG | LT1430CNR | GuyLewin | [GuyLewin/SmartIR](https://github.com/GuyLewin/SmartIR/blob/16ca78e522c6b1c5188a680550016e0cb344b971/codes/climate/1071.json) |  |
| climate/9329 | MAXE | RC-04 (Remote) | raphael1688 | [raphael1688dev/SmartIR](https://github.com/raphael1688dev/SmartIR/blob/98092f69a066cf3b76b035d114fd3a41346fb7c4/codes/climate/1089.json) |  |
| climate/9330 | MAXE | RC-05 (Remote) | raphael1688 | [raphael1688dev/SmartIR](https://github.com/raphael1688dev/SmartIR/blob/98092f69a066cf3b76b035d114fd3a41346fb7c4/codes/climate/1090.json) |  |
| climate/9331 | Mitsubishi Electric | MSY-GM18VA, MSY-GE10VA, MSY-GH13VA | junknstuff | [junknstuff/SmartIR](https://github.com/junknstuff/SmartIR/blob/ea270408824b33f2347894137707137ca2263e3c/codes/climate/1145.json) |  |
| climate/9332 | Mitsubishi Electric | MSZ-FH35VE2 | Niklas Noem | [noenik/SmartIR](https://github.com/noenik/SmartIR/blob/d9642322c5d51c8e1f9e52b8417b3170d9f7839d/codes/climate/9998.json) | 7 of 288 |
| climate/9333 | Mitsubishi Electric | MSZ-FS06NA, MSZ-FS09NA, MSZ-FS12NA, MSZ-FS15NA and 1 more | DDriggs00 | [DDriggs00/SmartIR](https://github.com/DDriggs00/SmartIR/blob/1ab1a98e255dd6a3a09f358a80af05f103a3d5f7/codes/climate/1141.json) |  |
| climate/9334 | Mitsubishi Electric | MSZ-WN35VA | kobimx | [kobimx/Infrarize](https://github.com/kobimx/Infrarize/blob/df0213b004dab21ae29c29f1a390f881e9c9751d/codes/climate/8802.json) | 16 of 297 |
| climate/9335 | Panasonic | A75C3190 (Remote) | Reonlee | [reonlee8355/SmartIR](https://github.com/reonlee8355/SmartIR/blob/db9d62d5908a7af26de523ce5fa678e70eab1f21/tools/panasonic_a75c3190/8479.json) |  |
| climate/9336 | Panasonic | S-100PK2E5B | michalzxc | [litinoveweedle/SmartIR](https://github.com/litinoveweedle/SmartIR/blob/2be7d7c534b14622bd5a638d5a27254a6e34267b/codes/climate/1032.json) ([pull request](https://github.com/litinoveweedle/SmartIR/pull/151)) | 12 of 3036 |
| climate/9337 | Samsung | AM018TNVDCH | Kayron013 | [marsh4200/ar_smart_ir](https://github.com/marsh4200/ar_smart_ir/blob/7797b844362195b74730cfb0d2d10e649e60d331/custom_components/ar_smart_ir/codes/climate/1410.json) |  |
| climate/9338 | Samsung | AQV12VBCN | lonsdaleite | [lonsdaleite/SmartIR](https://github.com/lonsdaleite/SmartIR/blob/eaa0352cd3979d6b4c889985df954ec535142ae5/codes/climate/8001.json) |  |
| climate/9339 | Sanyo | SAP-KM97GHS5A | kymap010 | [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR/blob/dd6508f044e5ff1371f3e095080ded5d3771228f/codes/climate/1502.json) ([pull request](https://github.com/smartHomeHub/SmartIR/pull/1545)) |  |
| climate/9340 | Sanyo | WL-9S0 (Remote) | edwinyoo44 | [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR/blob/a6a4800b7d664f62055560447c282abd7082506a/codes/climate/1502.json) ([pull request](https://github.com/smartHomeHub/SmartIR/pull/569)) |  |
| climate/9341 | Shinwoo | SFC1-S2.5K, SFC1-S3K, SFC1-S3.5K, SFC1-S4KH and 1 more | ha-blh | [ha-blh/SmartIR](https://github.com/ha-blh/SmartIR/blob/613a41cb6bb1c2ad0e59e803afd5731c8440a080/codes/climate/3100.json) | 1 of 261 |
| climate/9342 | Tornado | Unknown | myakove | [myakove/SmartIR](https://github.com/myakove/SmartIR/blob/23eafc3f48cc18353ad642bd76b5a5e0922ff68d/custom_components/smartir/codes/climate/9001.json) | 1 of 31 |
| climate/9343 | Toshiba | WH-RA05JJ (Remote) | Reonlee | [reonlee8355/SmartIR](https://github.com/reonlee8355/SmartIR/blob/baa1808fe530b2ef8a1f53d90845bec2b1aff231/tools/toshiba_8355/8355.json) |  |
| fan/3200 | KDK | U48FP | tchpeng | [tchpeng/SmartIR](https://github.com/tchpeng/SmartIR/blob/e6c866fb9de23e3a9273c424203daf0cb10ac0ae/codes/fan/1411.json) |  |
| fan/3201 | Korichi | KRC-6319 | tuannm151 | [tuannm151/SmartIR](https://github.com/tuannm151/SmartIR/blob/f9013631e09c8240b1d7b2b7e37021f6a84ba974/codes/fan/korichi_krc_6319.json) |  |
| fan/3202 | Orient | Aeon | KillDozerX2 | [KillDozerX2/SmartIR](https://github.com/KillDozerX2/SmartIR/blob/a1ce2613eb0c476e5d740f75d2d3a637fd748b30/codes/fan/2000.json) |  |
| fan/3203 | Panasonic | F-60GDN, F-60GDS | tuanminh20 | [tuanminh20/SmartIR](https://github.com/tuanminh20/SmartIR/blob/598fe5299f6b9e1cea698f0e8676346a4071e615/codes/fan/1221.json) |  |
| media_player/3200 | Cambridge Audio | 551R | AThomsen | [AThomsen/SmartIR](https://github.com/AThomsen/SmartIR/blob/ebb50f694f0515472ca165600263650855ca7411/codes/media_player/1500.json) |  |
| media_player/3201 | Hisense | Unknown | DealingLace | [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR/blob/b3dd529495f4c5b7ecc7c100554fe72e2be9003d/codes/media_player/1611.json) ([pull request](https://github.com/smartHomeHub/SmartIR/pull/1324)) |  |
| media_player/3202 | Kenwood | VR-506 | Alarez777 | [Alarez777/SmartIR](https://github.com/Alarez777/SmartIR/blob/ac4bc84fdd88f4352e86b4ccf1249ec9d8b2ca4c/codes/media_player/1620.json) |  |
| media_player/3203 | Logitech | Pure-Fi Elite | Cortez01 | [adriB0u/SmartIR](https://github.com/adriB0u/SmartIR/blob/e32522425b7ee93d29641a9177f76a9aa2735a55/codes/media_player/8888.json) |  |
| media_player/3204 | Movistar | FTTH TV Box | martinpaoloni | [martinpaoloni/SmartIR](https://github.com/martinpaoloni/SmartIR/blob/dcf11bfc5f0e189aeab01e7854157b0da92b5dd6/codes/media_player/1390.json) |  |
| media_player/3205 | Pioneer | VSX-1014 | ssenhorst | [ssenhorst/SmartIR](https://github.com/ssenhorst/SmartIR/blob/d3f92e660fae25ef6054ef95fe7fece2a5a25fb8/codes/media_player/1410.json) |  |
| media_player/3206 | SMSL | SU8 | chshl | [chshl/SmartIR](https://github.com/chshl/SmartIR/blob/4980ff6a981fb09d30532a7a021642562f2269d7/codes/media_player/2000.json) |  |
| media_player/3207 | TCL | P733W | Shane Gordon | [s-gordon/SmartIR](https://github.com/s-gordon/SmartIR/blob/9a9ea69956f21eedf8099e93691a7c53f39be5f1/codes/media_player/1182.json) |  |
| media_player/3208 | Totalplay | DIW362 | Alarez777 | [Alarez777/SmartIR](https://github.com/Alarez777/SmartIR/blob/e6ed907d763c5e6720117cd6354baa6f390ea70f/codes/media_player/1600.json) |  |

Also left out, both of climate/9323 (Hisense HAC18JDN): the heating, which had the same signal for every temperature, and the drying, whose signals were those of another remote.

The Daikin, Panasonic A75C3190 and Toshiba files by Reonlee and the AEG one by KirovAir were generated from the description of the protocol, not captured one by one. The author of the Toshiba one (climate/9343) says that it was not compared with the real remote.

## Models added to files that were already here

Other copies had files whose signals are the same as those of one of ours, for a model that we did not list. Those models were added to 16 files, after checking that each signal also stands for the same mode and temperature.

| File here | Models added | Found in |
|---|---|---|
| [climate/1063](../codes/climate/1063.json) | NF242C2 | [m3baid/SmartIR](https://github.com/m3baid/SmartIR/blob/f0a4d297a1a90c9c45dc37c72bb97054a017b40d/codes/climate/1071.json) |
| [climate/1137](../codes/climate/1137.json) | MSZ-HR50VF | [osorionicolas/SmartIR](https://github.com/osorionicolas/SmartIR/blob/bb8adaf1182135ab12d7e427f4562d5e5d72e037/codes/climate/1144.json) |
| [climate/1137](../codes/climate/1137.json) | RH18A 948CL (Remote) | Not written down |
| [climate/1266](../codes/climate/1266.json) | RAS-07PKVP-E, RAS-10PKVP-E, RAS-13PKVP-E, RAS-16PKVP-E, RAS-18PKVP-E | [cserem/SmartIR](https://github.com/cserem/SmartIR/blob/7627df5d36ed150dbfb35940766d1572df247cbd/codes/climate/new_toshiba_climate.json) |
| [climate/1266](../codes/climate/1266.json) | WH-H06JE (Remote) | Not written down |
| [climate/1394](../codes/climate/1394.json) | Samsung ARXXTSHQBURN | [setterlee/SmartIR](https://github.com/setterlee/SmartIR/blob/96fa21822ccd4bf613eb8b23f3461c48ba921b29/codes/climate/1405.json) |
| [climate/1394](../codes/climate/1394.json) | Qlima SJ-A 2522 | [noenik/SmartIR](https://github.com/noenik/SmartIR/blob/d9642322c5d51c8e1f9e52b8417b3170d9f7839d/codes/climate/9999.json) |
| [climate/1394](../codes/climate/1394.json) | Grundig GIN120 | [domoszg/SmartIR](https://github.com/domoszg/SmartIR/blob/0280d693d7055e756c993400fb1973dcc1b816a1/codes/climate/9000.json) |
| [climate/1394](../codes/climate/1394.json) | BGH BSE23CNS | [fenix24dev/SmartIR](https://github.com/fenix24dev/SmartIR/blob/c18cfacb0388c6c202d156beeaa38f19977bd0f2/codes/climate/1530.json) |
| [climate/1394](../codes/climate/1394.json) | Electrolux EXP12HN1WI | [konkubino/SmartIR](https://github.com/konkubino/SmartIR/blob/e9a6d74c3715917c0f0105fa828ffb69ac27dc14/codes/climate/1706.json) |
| [climate/1394](../codes/climate/1394.json) | Toshiba RAS-12U2KH3S-EE | [disafronov/SmartIR](https://github.com/disafronov/SmartIR/blob/3dba6fd07108d0f5362f6cfd209be5b273bd7a54/codes/climate/1266.json) |
| [climate/1394](../codes/climate/1394.json) | Kolin KSM-IW10-AE | [smartHomeHub/SmartIR, pull request 467](https://github.com/smartHomeHub/SmartIR/pull/467) |
| [climate/1394](../codes/climate/1394.json) | Zanussi ZACS/I-09 HS/N1 | [smartHomeHub/SmartIR, pull request 1156](https://github.com/smartHomeHub/SmartIR/pull/1156) |
| [climate/2740](../codes/climate/2740.json) | Midea RG10A(B2S)/BGEF (Remote) | [appaquet/SmartIR](https://github.com/appaquet/SmartIR/blob/b97137d9c165e4a7231e8f3bda39783d2050fb4a/codes/climate/1394.json) |
| [climate/3241](../codes/climate/3241.json) | Daikin FTKB35WMVMV | [Vuong-Dao/SmartIR](https://github.com/Vuong-Dao/SmartIR/blob/15b5c786a2b687a193b7cb4c9bdd56a0544a196f/codes/climate/1001.json) |
| [climate/3680](../codes/climate/3680.json) | Samsung AR3500 Series | [Locoxella/SmartIR](https://github.com/Locoxella/SmartIR/blob/909b90d91436da566f4d95362e5a99cc99d0e55a/codes/climate/1409.json) |
| [climate/5126](../codes/climate/5126.json) | FTXF50WVMA | [sbennell/SmartIR](https://github.com/sbennell/SmartIR/blob/ca2c6d4b98ee89141d25303fdd84b8afa022da7f/codes/climate/1188.json) |
| [climate/7285](../codes/climate/7285.json) | AR-RCG1J (Remote) | [smartHomeHub/SmartIR, pull request 1194](https://github.com/smartHomeHub/SmartIR/pull/1194) |
| [climate/7401](../codes/climate/7401.json) | ACiQ-09FM-HH-MD, ACiQ-12FM-HH-MD | Not written down |
| [media_player/1360](../codes/media_player/1360.json) | HD82 | [AThomsen/SmartIR](https://github.com/AThomsen/SmartIR/blob/45654ea8856ae762c752bda07012344d4b11448c/codes/media_player/1361.json) |
| [media_player/1380](../codes/media_player/1380.json) | MiBox3 | [Chen-IL/Home-Assistant-Config](https://github.com/Chen-IL/Home-Assistant-Config/blob/d9ceeddc7ce19d1288d06e53535ab9254abb03bc/custom_components/smartir/codes/media_player/9520.json) |
| [media_player/3011](../codes/media_player/3011.json) | DHT-S517, DHT-S517K | [smartHomeHub/SmartIR, pull request 1090](https://github.com/smartHomeHub/SmartIR/pull/1090) |
| [media_player/3049](../codes/media_player/3049.json) | ET60 Series | [marcus2799/SmartIR](https://github.com/marcus2799/SmartIR/blob/654993abdf4c8f48c7b568d0b0f6dfc55637785d/codes/media_player/1030.json) |
| [media_player/3049](../codes/media_player/3049.json) | TH-L39B6A | [elcarabo/SmartIR](https://github.com/elcarabo/SmartIR/blob/e67996daa48c0e8f4a9378b48ff582ac077594b3/codes/media_player/1700.json) |
| [media_player/3049](../codes/media_player/3049.json) | VT60 | [smartHomeHub/SmartIR, pull request 528](https://github.com/smartHomeHub/SmartIR/pull/528) |
| [media_player/3068](../codes/media_player/3068.json) | UE32N4010 | [sghnsk/SmartIR](https://github.com/sghnsk/SmartIR/blob/fe62e062921af671252b6f3df04e560bb2233caa/codes/media_player/8801.json) |
| [media_player/3068](../codes/media_player/3068.json) | UE40EH5000WXZT | [smartHomeHub/SmartIR, pull request 712](https://github.com/smartHomeHub/SmartIR/pull/712) |
| [media_player/3071](../codes/media_player/3071.json) | FST-ZX8 | [Alarez777/SmartIR](https://github.com/Alarez777/SmartIR/blob/00ca7f611faf5b168c18a79db720c2d2f82f33d3/codes/media_player/1021.json) |
