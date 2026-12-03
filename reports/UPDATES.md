# 上游变更与待审阅候选

检查时间：2026-12-03T02:35:16.940718+00:00（UTC）。
检查 73 个已登记仓库；发现 522 个未审阅源码构建。

发现阶段只下载计算哈希、读取声明字段和主机名，不通过 list、init 或巡检执行。待审构建分三条通道：

- **自动收录**（116 个）：已登记仓库的新 key 或已有 key 的严格升级；复核来源、排除规则、重复源和两端同轮匿名阅读后写入清单。
- **试跑但不收录**（406 个）：新增目的地、凭据能力或重复来源等情况照常隔离试跑，结果见 [候选试跑短名单](CANDIDATES.md)，收录仍需人工审阅。
- **不执行**（37 个文件）：未登记仓库只列出，不下载、不执行。

每轮最多试跑 40 个候选，自动收录通道优先；本轮安排 40 个。

候选排除官方原版、转引，以及未严格高于官方版本的社区同 key 源。

## 源码变动

| 名称 | key | 版本 | 仓库 | 最低应用版本 | 通道 | 说明 | SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 爱看漫 | ikmmh | 2.1.2 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：137syh.github.io | fdab1f9f87c055e33fdf069a744ef1ed60c1f421c4c85806b5e69412be9a6ee3 |
| vomic | vomic | 1.2.0 | 137syh/venera-syh | 1.5.0 | 试跑但不收录 | 版本 1.2.0 未严格高于清单现有版本 1.2.1 | 525cf99fc99d62991069c3c01ecaff16b4044804ec451743ec7188af3f853846 |
| 漫蛙吧 | manwaba | 1.0.3 | zakkida/venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.0.3 未严格高于清单现有版本 1.1.3 | 6d85a9a18d2f44fb8b71ef598e6a74fb9de4b0ddd0260b3a6cb57fc05753f481 |
| Lanraragi | lanraragi | 1.2.0 | zhimouzhou/venera-manga-sources | 1.4.0 | 试跑但不收录 | 版本 1.2.0 未严格高于清单现有版本 1.2.1 | b2bc20d13979a40bb5973ac56c6fcdaccc096bd95adcafc8e2317c9eda44e130 |
| 腾讯动漫 | ac_qq | 1.0.1 | Angus-fw/venera-configs | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | c36110d27ea41a64fdd9f1180bc3cf4b0936b0cdffa0fb30a14c5c8c64612236 |
| 漫蛙漫画 | mwuu | 1.2.0 | Angus-fw/venera-configs | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 1cd62034164549749d971b15a7ac1e085c6d9b9bd721029038660d1635f1d49b |
| 快看漫画 | kuaikan | 1.0.3 | Angus-fw/venera-configs | 1.0.0 | 试跑但不收录 | 新增凭据能力：account、cookie、deletecookies、login、loginh、loginwithwebview | a2a515bde9bb5c7b7c1b22417559e7d4db03e872523cef4053b9808c11cf93de |
| 禁漫天堂 | jm | 1.9.4 | BB-CHICKEN/venera-jm | 1.16.0 | 自动收录 | 1.9.3 → 1.9.4，未新增主机名 | fc26300c3e48c82eabb670c1a425d02a3e63c98b3ca8c6366a1b0dae5f6ca584 |
| 腾讯动漫 | tencent_comics | 1.1.3 | Junkrat9527/venera-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | e696aaf1b4fb36d0bc29591fc407854c89e43ff4280211233192eb66b45963ed |
| NoyManga | noymanga | 1.1.3 | hgnbh/sw | 1.6.0 | 试跑但不收录 | 版本 1.1.3 未严格高于清单现有版本 1.1.5 | feffe371db3a294e17202041e2da0b0b021f1a0f810c3eaf55e79ab847cf0fde |
| 少年ジャンプ＋ | shonen_jump_plus | 1.1.2 | cattoldme/venera-configs | 1.2.1 | 试跑但不收录 | 版本 1.1.2 未严格高于清单现有版本 1.2.0 | a3f346b5569d945c4953ef32dd017735ddf81ecc0b0e5929cb79de69ea59e848 |
| 咚漫漫画 | dongman | 1.0.0 | cattoldme/venera-configs | 1.6.0 | 试跑但不收录 | 不同 key 指向清单中已有的站点，待核对分区或语言版本 | db829f439e27dc33c3ae3303646fa780efe7d2c37ee9c777df1f041d7631485d |
| 包子漫画 | baozi | 1.1.7 | ChopDream/venera-source-hub | 1.0.0 | 试跑但不收录 | 版本 1.1.7 未严格高于清单现有版本 1.1.7 | 81214391b7fb95d8e632381d92f284e26939c4b465abed5a0cb324606564e1be |
| 禁漫天堂 | jm | 1.4.2 | ChopDream/venera-source-hub | 1.5.0 | 试跑但不收录 | 版本 1.4.2 未严格高于清单现有版本 1.9.3 | 1b195b4ecd0bcbed61546d11761f6d0c8b027588564da7d28368f2f4645d5b16 |
| nhentai | nhentai | 1.1.2 | ChopDream/venera-source-hub | 1.0.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 9379d8441f42d06a7835cee6b21519ea8a951eb01c476402d00dce721ffeaec6 |
| MYCOMIC | mycomic | 1.1.2 | ChopDream/venera-source-hub | 1.4.6 | 试跑但不收录 | 版本 1.1.2 未严格高于清单现有版本 1.2.0 | f35e2e7cb531f7591e81a5edf41ab6303880686f0009c7477f77154e9511f07f |
| Komiic | Komiic | 1.1.1 | coldnighten/venera-configs | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 09745417a434adb03de541685c53a39340ec842b70ef193542b0273139f3a5ec |
| ehentai | ehentai | 1.2.0 | coldnighten/venera-configs | 1.5.3 | 试跑但不收录 | 版本 1.2.0 未严格高于清单现有版本 1.2.0 | 5e84f24b495acc4564660ef4d99fe260626205ac71ad2aa14e9c18aa6c1c011e |
| 漫蛙吧 | manwaba | 1.1.0 | coldnighten/venera-configs | 1.4.0 | 试跑但不收录 | 版本 1.1.0 未严格高于清单现有版本 1.1.3 | 1f86b7eac78866624f514a6c919a9780ce89b7ad1e8676863546c08a2f111ae5 |
| Lanraragi | lanraragi | 1.2.0 | coldnighten/venera-configs | 1.4.0 | 试跑但不收录 | 版本 1.2.0 未严格高于清单现有版本 1.2.1 | 323a61b9905979c5e0ebd50fe7e119cb3bc67a62aa7d7bbdc57b70dc4c5ef9a1 |
| カドコミ | comic_walker | 1.1.0 | coldnighten/venera-configs | 1.6.0 | 自动收录 | 1.0.1 → 1.1.0，未新增主机名 | 926ea5a941994d321df046149a91220244ba710e3dde52356939d7af1d19d67a |
| 肉漫屋 | roum27 | 1.1.0 | coldnighten/venera-configs | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 3745f74ccfa8b3b00b5199f2f3946f954bc94e02b9d0e80438e087053215b7e4 |
| W漫画 | wmanhua | 1.0.3 | coldnighten/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | e7dda68f4770edfad5e0bf4842c7e7ed2b0542112e72627bf67ee08716850446 |
| 漫画屋 | mhua5 | 1.1.0 | coldnighten/venera-configs | 1.6.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、login、password | ca3190f8c8195047def754315cbc8c4ff8ec5a5a0f5ba31b1a62a96ac19ae378 |
| 巴卡漫画（Inkveil预加载版） | dxmsk_bakamh_preload | 0.2.1 | dxmsk/Venera-Sources | 1.6.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、getcookies、login、loginwithwebview、password | a9131263b147950ef70ae9339652772b9fbce68dca5d882ad2e10819638f7f16 |
| 包子漫画 | baozi | 1.1.7 | fuluoydebende/venera-configs-fixed | 1.0.0 | 试跑但不收录 | 版本 1.1.7 未严格高于清单现有版本 1.1.7 | dc8902797555ded67e74ea1ce7516b3f9824bfe56c5b6ae0fb6fb5e01a15d217 |
| Picacg | picacg | 1.0.7 | fuluoydebende/venera-configs-fixed | 1.0.0 | 试跑但不收录 | 新增主机名：picacomic.com | 878fb51af54a06f361ba31053852e80146c75065615bc3098202d83dc1585c77 |
| nhentai | nhentai | 1.1.1 | fuluoydebende/venera-configs-fixed | 1.0.0 | 试跑但不收录 | 版本 1.1.1 未严格高于清单现有版本 1.1.1 | 921fe64a5b188abb56fecc56d3b1cb53ec9450ed67b68e554d4a3da63d597d99 |
| comick | comick | 1.2.1 | fuluoydebende/venera-configs-fixed | 1.4.0 | 试跑但不收录 | 版本 1.2.1 未严格高于清单现有版本 1.3.0 | 698032e28a7498e6d2a33ef3dd99324d2dd4220e93363ab9ecb62b42ca70ab64 |
| 优酷漫画 | ykmh | 1.0.1 | fuluoydebende/venera-configs-fixed | 1.4.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.7 | 7510025f800dba6d44d424af2ab1b43f214d01e753ab9afbf92f11b405fe2ae3 |
| GoDa漫画 | goda | 1.2.2 | fuluoydebende/venera-configs-fixed | 1.4.0 | 试跑但不收录 | 新增主机名：godamanga.com | bf6e42a568824d063b32172dd733babb4643dab917097d21156f571aa4f4111f |
| Pixiv | pixiv_token | 0.3.35 | gallhall/venerav-configs | 2.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 81b538dcdbbdf438d0b06e0855d3cf9fcf792ff7447873e52e7073f7d8f7dcb8 |
| Hanime1.me | hanime1 | 2.4.0 | gallhall/venerav-configs | 2.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 75628a9e8392a0630b713cf443cccfd1c16347ff303420ec7f32702f5e8beafb |
| Hanime1 H漫画 | hanime1_comics | 1.2.1 | gallhall/venerav-configs | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 729836e4e65b01161f5ba1f9998fdc1630d08dd6407e480f063d578cfa7ea7c7 |
| 包子漫画 | baozi | 1.2.2 | handahao666-boop/venera_comic_source | 1.0.0 | 试跑但不收录 | 新增主机名：www.baozimh.com | d1907a2788fe9f6c3f91282c458ea3564dd0cdd7be04f6abe543b1ef98108825 |
| 嗶哩漫畫 | bilimanga | 1.2.7 | handahao666-boop/venera_comic_source | 1.6.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 4304ce11e947b6a9f5d0caebe43ed5b2c21711c4bc68c0f6799a62ca76927d3d |
| 拷贝漫画 | copy_manga | 1.7.2 | handahao666-boop/venera_comic_source | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 3b96bb8d7338b89d295ba6be2615c3ff7a1bde3a857141ae7777e5bd068dd40a |
| 飞翔漫画 | ffppt | 1.0.8 | handahao666-boop/venera_comic_source | 1.0.0 | 试跑但不收录 | 新增主机名：dmlimg.youjieke.host、raw.githubusercontent.com | de1f3fc4d01a48908015e4421d73a3b3de258f47bdd8c3135536ef3dc7df9a47 |
| 瓜子漫画 | guazimanhua | 1.0.4 | ZhiLin-Sam/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | b93ad63c5e0ac1a41c77ab95e7561f20718ad46228fb9b6b8fbb8196c3f56dc6 |
| 爱看漫 | ikmmh_v2 | 3.0.1 | handahao666-boop/venera_comic_source | 1.0.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 07f50486363d7730f752a050a55572aaf1bb758c3f88abbf968803ae9165498c |
| Komiic | Komiic | 1.0.8 | ZhiLin-Sam/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | ad74a243c07ebc549254e75162fceb81097e6755054e1902ca81e0327370bd68 |
| 腾讯动漫（正版） | qq_comic_official_v1 | 1.0.3 | ZhiLin-Sam/venera-sources | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | fd53172968ebc576a69d8bda73b8e576589a28b469e84a46890692b93e1256b6 |
| W漫画 | wmanhua | 1.0.3 | handahao666-boop/venera_comic_source | 1.4.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 113b94d281f16f53877f75c18df909c2e0b3e3233746cb99ac7b3976e6cc0398 |
| LINE WEBTOON | webtoons_zh_hant | 1.0.0 | ZhiLin-Sam/venera-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.1 | d4bc4b0641af7533e2a7ca1bd358c099ce2844a57721f256b9e8c42a3664bfb6 |
| CxC | cxc | 1.0.3 | ZhiLin-Sam/venera-sources | 1.6.3 | 试跑但不收录 | 版本 1.0.3 未严格高于清单现有版本 1.0.4 | d6f5fbaff90113ca450685f6e9fd0547f83bf3627c896edc9a83921a5f943a04 |
| 栗子漫画 | lizimh | 1.2.4 | handahao666-boop/venera_comic_source | 1.2.2 | 试跑但不收录 | 版本 1.2.4 未严格高于清单现有版本 2.33.27 | 51450326c6bff18d8fde7744aff9d822e2341908c4863fd7c48af28ce42f9ac7 |
| 漫画社 | manhuashe | 1.0.2 | handahao666-boop/venera_comic_source | 1.6.3 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 4e2c017de4fdc437ecd1ad792b45f6da33f967f00c5feb31ee94f0171a0b96d8 |
| 漫画屋 | manhuawu | 1.0.1 | handahao666-boop/venera_comic_source | 1.6.3 | 自动收录 | 登记仓库的新 key，使用匿名样本 | f35000f0f4b331017dfbf9f9041eaebdc4061d9a8dd23937c7714302c8a4524a |
| 六漫画 | sixmh | 1.0.1 | handahao666-boop/venera_comic_source | 1.6.3 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 98a3f42e0108cf9921ea35c11d7a607c0f504a532cf9c0298b5802b36829f084 |
| 漫画160 | mh160 | 1.0.0 | handahao666-boop/venera_comic_source | 1.6.3 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 128fa2bafac08ee8765d55409562823e1c3995a6dad396707c8f2802ecf6f6dc |
| GlobalComix 中文 | globalcomix | 1.0.0 | handahao666-boop/venera_comic_source | 1.6.3 | 试跑但不收录 | 新 key 涉及凭据能力：cookie | 7c01a03df62049c6ea6842909dd891b5393cbf3a2e7ab01a0a3fe8c152edbbbc |
| 快看漫画 | kuaikanmanhua | 1.0.0 | handahao666-boop/venera_comic_source | 1.6.3 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 27c142534cee69f5f66a60697cf5d34ceed69cc49730f76a662bfda693e76ec2 |
| 熱辣漫畫 | relamanhua | 1.0.0 | handahao666-boop/venera_comic_source | 1.6.3 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 02e74b777aa3e51bc06a0bb6550c73a785be98e0bb79f55baa83bce5e9106e59 |
| Comic Fury 中文 | comicfury | 1.0.0 | handahao666-boop/venera_comic_source | 1.6.3 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 139f25c4afc5516a2eb359c4e82fb5d0081302f4001b531306f8594fab1cd02e |
| 無限動漫 | comicabc | 1.0.0 | handahao666-boop/venera_comic_source | 1.6.3 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | dd1acef0061d04bd134e21bdcb37d250407a362358e0feb27b917ca116bd3597 |
| 喜漫漫画 | favcomic | 1.0.0 | handahao666-boop/venera_comic_source | 1.6.3 | 自动收录 | 登记仓库的新 key，使用匿名样本 | b7190951bd24f1adc6a1d7df4a73d69d8e0bcb7bb0e8cb14f3a152479755c844 |
| 极速漫画 | jisumanhua | 1.0.0 | handahao666-boop/venera_comic_source | 1.6.3 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 38eb4053fc3342a4872b30371d7f28966cdd422ffd9e14828eab92b74143768e |
| 漫本 | manben | 1.0.1 | handahao666-boop/venera_comic_source | 1.6.3 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.1.0 | d043c8fd82bbdbda1d3be667688ed0e6fb9a7be9bc26c146721ce26b8e05e250 |
| ehentai | ehentai | 1.2.1 | hea784/venera-configs | 1.5.3 | 自动收录 | 1.2.0 → 1.2.1，未新增主机名 | 588a14db18b9c8126e6a3b4864c3f2a374fea686cf3de7bb0d1c4a9d9dd34053 |
| 爱看漫 | ikmmh | 1.0.7 | hea784/venera-configs | 1.0.0 | 试跑但不收录 | 同 key 有更高版本的候选 3.0.2 | 17feac517145ec2b6b46db2026b8dea1bf4578ce1b66ac12ebce36a1046d6588 |
| hitomi.la | hitomi | 1.1.3 | hea784/venera-configs | 1.4.6 | 自动收录 | 1.1.2 → 1.1.3，未新增主机名 | 8ba27a5dee5e7f62c10f73144c1de0ee210d1d244e6e4dbaaf7b5e03fe1de875 |
| 再漫画 | zaimanhua | 1.0.3 | hea784/venera-configs | 1.0.0 | 自动收录 | 1.0.2 → 1.0.3，未新增主机名 | 194683168d15f9a19bb1029d259cf29f3c59bf4881cd0df563cd82df41db15f3 |
| カドコミ | comic_walker | 1.0.2 | hea784/venera-configs | 1.6.0 | 试跑但不收录 | 同 key 有更高版本的候选 1.1.0 | ed7bb3b1b764021a79a95253561d1b4279fec5e8d749c98785b8481ab410a6e5 |
| CCC追漫台 | ccc | 1.0.2 | hea784/venera-configs | 1.6.0 | 试跑但不收录 | 版本 1.0.2 未严格高于清单现有版本 1.0.2 | 89743e3f5d48a5b8d063c3209097c0249cc5b3e2b0a862552235ca38108dc804 |
| 漫画人 | manhuaren | 1.0.1 | hea784/venera-configs | 1.6.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.1 | 7953ba194590d960e21fe25f5a6ec440203436184beb685bb12bbe28a4d318e2 |
| H-Comic | hcomic | 1.0.1 | hea784/venera-configs | 1.6.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.1 | 7d62ecc297375fbb0b7428e6fd34983106223d7a4412e7df9a3b078001908839 |
| 拷贝漫画 | copy_manga | 1.4.4 | hea784/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | cfc7ddb4645bd99fe7fdf2c161cccd45c9cbb62e1164570c5f220cc16536af40 |
| 拷贝漫画M | copy_manga_multi_accounts | 1.4.2 | hea784/venera-configs | 1.6.0 | 自动收录 | 1.4.1 → 1.4.2，未新增主机名 | 015642798121aa45426c7677e73c50b2b298d9dfb5650dd2e28342f010911341 |
| 禁漫天堂 | jm | 1.4.3 | hea784/venera-configs | 1.5.0 | 试跑但不收录 | 版本 1.4.3 未严格高于清单现有版本 1.9.3 | 369aec5926049c85b7f1b906b1f603b53a0fada49ef68eb68890399fb35ef01c |
| 动漫屋 | dm5 | 0.2.1 | hea784/venera-configs | 1.6.0 | 试跑但不收录 | 版本 0.2.1 未严格高于清单现有版本 7.0.3 | 1a0824caf0a2e50c5cf58e78510a269a16132fed75a1b2a47e3f5356c647650f |
| Mangabz | mangabz | 0.2.1 | hea784/venera-configs | 1.6.0 | 试跑但不收录 | 版本 0.2.1 未严格高于清单现有版本 1.0.0 | dbec3e86f137dcb04da56c490d61f3ab0c2e1ff848eec432249da2ed581889ce |
| 极速漫画 | one_kkk | 0.2.1 | hea784/venera-configs | 1.6.0 | 试跑但不收录 | 版本 0.2.1 未严格高于清单现有版本 2.0.0 | e03fed20ae9e527ea4e2a2231ec9791df8d7a4e64f811499f3c0d5b6e4557c91 |
| 野蛮漫画 | yemancomic | 0.1.2 | hea784/venera-configs | 1.6.0 | 试跑但不收录 | 版本 0.1.2 未严格高于清单现有版本 0.1.2 | 8e9564b9d048ae8c916a71aea7adf53b3b7cbcc941baea4bd2662f34be7d21c6 |
| AO3 同人图文 | ao3 | 1.0.1 | hgnbh/sw | 1.4.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | fe73cde6653ee4ac991ea871a94ba5ecba381adb5db46b37996f34bf6e9bd125 |
| 嗶哩漫畫 | bilimanga | 1.1.3 | hgnbh/sw | 1.6.0 | 试跑但不收录 | 版本 1.1.3 未严格高于清单现有版本 1.1.7 | 555e08f8d7dd2f0e8f95541dd644d0ccaf6e09309c41a979de00349ff8738c1a |
| カドコミ | comic_walker | 1.0.2 | hgnbh/sw | 1.6.0 | 试跑但不收录 | 同 key 有更高版本的候选 1.1.0 | 7d965185909caf11829df04a20e74b6c57dee372a71a9a5528da3b165f48fa52 |
| 拷贝漫画 | copy_manga | 1.6.6 | ZhiLin-Sam/venera-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 06ea2676323e40e980cb8f8fba2b53a70733e7cade267e0261763c55e6b30155 |
| 动漫屋 | dm5 | 7.0.2 | hgnbh/sw | 1.6.0 | 试跑但不收录 | 版本 7.0.2 未严格高于清单现有版本 7.0.3 | 25f69ded59266a0ed04d69dfee08f147d5a45bd537e8f474142810dfa996af7e |
| 动漫啦 | dongman_la | 1.0.2 | hgnbh/sw | 1.4.0 | 试跑但不收录 | 版本 1.0.2 未严格高于清单现有版本 1.0.5 | ae7055749e31d9718abdfb14787c753210395597ca3a54f0c3903f14cb2302bf |
| 飞翔漫画 | ffppt | 1.0.1 | n3114576614-cell/N_venera_source | 1.0.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.3 | b86d41220d3fcfafd0799ac569332adfc0978c5ac0509a08cf077b6f51853d3e |
| 漫小肆 | mxs | 1.0.1 | hgnbh/sw | 1.5.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | f7445609e82ce00ca5c40f0895a36857d47da646d44dd4e6e8c6d587a0da410e |
| Pixiv 同人图 | pixiv | 1.0.1 | hgnbh/sw | 1.4.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.9.0 | eb85deae9758c8d27e26c6b126a7383d046356e996f5f35170711eacd89aa8e4 |
| 如漫画 | rumanhua_fixed_v15 | 1.2.7 | hgnbh/sw | 1.0.0 | 试跑但不收录 | 版本 1.2.7 未严格高于清单现有版本 1.2.8 | 8c0eaf511dc14b14abc85c8e565c900bbe3ed8296a8df5c61fc40022c6d65a3c |
| 优酷漫画 (修复版) | ykmh | 1.0.6 | yelongyue197-svg/venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.0.6 未严格高于清单现有版本 1.0.7 | f0b1979721bf81094772b4575c2cb1a6ebc774a58d4b3f3fa301a36b5a7d641f |
| 漫客栈 | mkzhan | 1.0.1 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.1.4 | 4b8e222d01cd8860a57da0a1e08a894b1f2f1ebb362864ba1db50eb94baae87f |
| 布卡漫画 | bukamh | 1.0.0 | YHQY-Dev/venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.2.9 | 32402780e73a061ea0c60431fd8ca3ad0b9a24ea61c1d7d81891d7133fdb0b78 |
| 看漫画 | kanman | 1.0.0 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 2.2.7 | 42ff5a70afda843fa9cc2cd12d8223dc6da3594b811fa7c4a0459794887c907f |
| 次元漫画 | cycomic | 1.0.0 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.3 | 942f29bd9a6834d7a7d9f7a5a115b3ff1164f0990828f4eb9c2358ed354303d7 |
| 包子 · 个人测试源 | personal_baozi | 0.1.0-alpha.3 | hp5588/venera-sources | 1.18.1 | 试跑但不收录 | 版本或源码待核对：版本必须是三段数字，无法确认的版本不得作为官方升级版收录 | 77c740765468e47a9e60b037a40d570cad7dd2602b94902fbbe983736a665a8d |
| 拷贝 · 个人测试源 | personal_copy | 0.1.0-alpha.2 | hp5588/venera-sources | 1.18.1 | 试跑但不收录 | 版本或源码待核对：版本必须是三段数字，无法确认的版本不得作为官方升级版收录 | 970460752771581cf49bf1252ec63191ebd3e01a6f16ef9505d27500cbcf3ae5 |
| 漫蛙 · 个人测试源 | personal_manwame_normal | 0.1.0-alpha.2 | hp5588/venera-sources | 1.18.1 | 试跑但不收录 | 版本或源码待核对：版本必须是三段数字，无法确认的版本不得作为官方升级版收录 | 8739d264f70a3ed7d150745da31f46fd16c2ee70603dbd016703105396236f5b |
| 51漫画 | manga51 | 1.1.0 | meaninglesslyy/venera-config | 1.6.0 | 试跑但不收录 | 版本 1.1.0 未严格高于清单现有版本 1.2.0 | 5a505f80319071bddf6f0de2b1bc2f32d9153bcb7c5d11679e7c1fe88ab3221e |
| 嗶哩漫畫 | bilimanga | 1.2.0 | meaninglesslyy/venera-config | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | e21b7984e309e0a1b730d737da914834ce15908b59c45c0d4d2be2627cecbbe2 |
| 如漫画 | rumanhua | 1.0.0 | meaninglesslyy/venera-config | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 017847c6901f8e491c28e6cb7b3da2a3475e6512b88374ecd41b7922dcca38a7 |
| zero搬运网 | zerobyw33 | 1.2.0 | meaninglesslyy/venera-config | 1.6.0 | 试跑但不收录 | 版本 1.2.0 未严格高于清单现有版本 1.2.0 | 17b9a4ae12100e367b54c116d5ee9810a9520eacbf7ab46cf930fe6485dd2fe7 |
| MangaCopy | mangacopy | 1.4.5 | istayheart/my-venera-sources | 1.6.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、authorization、login、password | d76d2188783092640407c4d2926a0b0f208e63059be480505250890ad865f66e |
| Komiic | Komiic | 1.8.3 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | d957a4de13948a967368975b43e947a3dc56cb094f02e4fa9b62f8339a5e678a |
| 百合会 | baihehui | 1.0.2 | LX7kM9/venera-configs | 1.4.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 356372e99f8b6836151cca6ddbd5bc46a8085cdc7ec06a91ea2442289e401758 |
| 香蕉漫画 | banana | 1.0.4 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 8ed30b390d9c74c696d045f6067336a0a46e607764a4c7d76357c46585595515 |
| 包子漫画 | baozi | 1.2.1 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：as2.baozimh.com、cdn.jsdelivr.net、cn.baozimhcn.com、cn.bzmgcn.com、cn.dinnerku.com、cn.kukuc.co、cn.twmanga.com、cn.webmota.com、s1.bzcdn.net、s2.bzcdn.net、static-tw.bzmgcn.com、tw.baozimhcn.com、tw.bzmgcn.com、tw.dinnerku.com、tw.kukuc.co、tw.twmanga.com、tw.webmota.com | 0fe528ef087e092a2d57ec32f2d9414642987e07ceaced9973c6ecf8acb1cb40 |
| 包子漫画 | baozi | 1.1.7 | zhimouzhou/venera-manga-sources | 1.0.0 | 试跑但不收录 | 版本 1.1.7 未严格高于清单现有版本 1.1.7 | ed698fbc58b216b0a22bc178947f56f637400629cd4a852bcda70b68b34349f3 |
| 哔哩漫画 | bilimanga | 1.6.2 | Junkrat9527/venera-sources | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 0480d3d33192a99f19c458dc3248996988a73a4493b829a8ea0c15f3083e0a63 |
| CCC追漫台 | ccc | 1.0.9 | Junkrat9527/venera-sources | 1.6.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 062c6d3948d728e97d529330b0db07b102b259302571a0aeb2ec0e213b38b5b5 |
| カドコミ | comic_walker | 1.3.2 | Junkrat9527/venera-sources | 1.6.0 | 试跑但不收录 | 新增主机名：comic-walker.com | 266cab4c1172866c25fb5b61f57f56502817b2c7dc14a707d67e5e8b1f3fdf0a |
| 拷贝漫画 | copy_manga | 2.3.1 | Junkrat9527/venera-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | ea1f834157acd3787eade0a4c436f172b46e983f576e46142aa650574f373ca5 |
| 动漫屋 | dm5 | 0.2.0 | zhimouzhou/venera-manga-sources | 1.6.0 | 试跑但不收录 | 版本 0.2.0 未严格高于清单现有版本 7.0.3 | 0adf399b0eab25937f07a9b6b23c044b7ebee8b75f1d30dcd55a1a8a4a5a400a |
| 咚漫 | dongman | 1.0.8 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | a4e34d9681a48022640c072842dc37ccb4099fd1f9c04d8ab51cc38ebfa57669 |
| 动漫啦 | dongman_la | 1.0.1 | n3114576614-cell/N_venera_source | 1.0.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.5 | f3599e84cdebd39aa3cf752e0b97b015ea673917314572cf52e567d81a12daba |
| 动漫啦 | dongman_la | 1.0.3 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.3 未严格高于清单现有版本 1.0.5 | 3da97ede8f94cce6127313d582a8dda391d7b74d04bbb125e95c246010ee5ac5 |
| 动漫啦 | dongmanla | 1.0.0 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 15a8e8970bd8142accb161272c6491082b193d8ceaad393025877effe63cf009 |
| ehentai | ehentai | 1.2.1 | VComic-org/venera-comic-source | 1.5.3 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 1aa135bfdba24d66eaea1cbd6c66eb4d6b7a97d62ffc8ef8361f2ce5eff6038b |
| 飞翔漫画 | ffppt | 1.0.2 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.2 未严格高于清单现有版本 1.0.3 | 9073ad30b4cbfd080f35154607610450db6a76fc56f1c4f1fb263c5502488318 |
| 古风漫画 | gfmh | 1.3.1 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 2b372bbc3dba44150a359b7475080d6ab6b70ec4f26bf143c1597c60e8619e0d |
| GoDa漫画 | goda | 1.2.4 | LX7kM9/venera-configs | 1.4.0 | 自动收录 | 1.2.1 → 1.2.4，未新增主机名 | d560801cd543d9cec07d1098b46f9992276cde9e904c5a8ff431a678a2f3415e |
| 瓜子漫画 | guazimanhua | 1.0.4 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 3b47fd313cc99c887b6d2fca7d320b6df72f72e52c0b322fe74ff1f683c3c489 |
| 嬉皮漫畫 | hipmh | 1.0.6 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 95a132f5468187e35cd9224cd0ae923ec544187a14a60d8bac376308218f2f1a |
| 爱看漫 | ikmmh | 3.0.1 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 同 key 有更高版本的候选 3.0.2 | 78cc44bb2c9a69225a3446698005d3d33080dedb67ff9d9e7cc43052e14190f8 |
| 禁漫天堂 | jm | 1.4.3 | VComic-org/venera-comic-source | 1.5.0 | 试跑但不收录 | 版本 1.4.3 未严格高于清单现有版本 1.9.3 | eb059a5ae6ad528bbcbfcfb2296a4b3945405bb5cab1faab326f1b374450d0b7 |
| 来漫画（分流） | laimanhua_split | 1.2.2 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | ed9c0d8a088d31aa8b45d311a7280c35d4b971c728c74b9fe3eead94e08cbb9b |
| Lanraragi | lanraragi | 1.2.3 | Junkrat9527/venera-sources | 1.4.0 | 试跑但不收录 | 新增主机名：127.0.0.1 | 55bc1f431f9e26af5a20a38cc26fc233595df10a00916ca519afc042f33ef8ad |
| 51漫画 | manga51 | 1.3.0 | Junkrat9527/venera-sources | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | edaebdf2b61473888cce47c9d2cf58cb0cfc49c6d2d2ae88bbba2314c851a82c |
| MangaDex | manga_dex | 1.9.4 | Junkrat9527/venera-sources | 1.4.0 | 试跑但不收录 | 新增凭据能力：accesstoken、authorization、cookie、loginrequiredmessage、refreshtoken | c1fda4f7542327ea9c35a485250b7f97ba51c65b831407a4f1474ee51728ae97 |
| Mangabz | mangabz | 1.0.0 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 45ea62f02ef64fa0ad1f176fe125572b78d326060d06bf2964c7f8bc5dd63192 |
| Mangabz | mangabz | 0.2.0 | Junkrat9527/venera-sources | 1.6.0 | 试跑但不收录 | 版本 0.2.0 未严格高于清单现有版本 1.0.0 | ac1d497bfe0ba800b84ae3f5f5d4d0bf07dccd1174e8e24198cf5eadf00623b1 |
| 漫画柜 | manhuagui | 1.2.2 | YHQY-Dev/venera-sources | 1.4.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | b7f7995704b42b31010edf007c6a069bef77d3a96d03b5dca2d3456c6e2b29a4 |
| 漫画人 | manhuaren | 2.0.0 | Junkrat9527/venera-sources | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 5adc51fbd180f7f4b987d9f36c1f06951d3507a61def96385af2b72eb078508d |
| 漫蛙吧 | manwaba | 1.0.3 | zhimouzhou/venera-manga-sources | 1.4.0 | 试跑但不收录 | 版本 1.0.3 未严格高于清单现有版本 1.1.3 | 2727adee5abf680436db5a962b460bd416bfdb3042c3e5b0256a595efe22323c |
| 漫网 | manwang | 1.3.4 | LX7kM9/venera-configs | 1.4.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | f4864ddfe001645b8b3e05285cc037ed844ddaa95802ff3a8863b177d40f5fb9 |
| 漫画1234 | mh1234 | 1.4.3 | LX7kM9/venera-configs | 1.4.0 | 试跑但不收录 | 新增主机名：hqread.cc、m.wmh1234.com、mh1234.com、reader.hqread.cc、wmh1234.com、www.wmh1234.com | a1d71934255b57ea7f7895a9bdedbfedceeda4fcdaec9aa765cd974792c985d5 |
| 漫画1234 | mh1234 | 1.0.1 | Junkrat9527/venera-sources | 1.4.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 6f410a9984f172b202bad08f4d12aed7629cde43fc02280edd3f4f443558aecc |
| 4399漫画网 | mh4399 | 1.0.5 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 4e25bc428ac5284288bc680eadcb810216b00c2e0df6840550eb198bc04647de |
| MOJOIN | mojoin | 1.0.8 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | eac0c6d5ff2f5f5658170e0f0288ea87294a90b698803f802e0dc9ac03ad98ac |
| MYCOMIC | mycomic | 1.1.1 | LX7kM9/venera-configs | 1.4.6 | 试跑但不收录 | 版本 1.1.1 未严格高于清单现有版本 1.2.0 | 0d1ee97148833716ff4b667872e28d14c751a17720c6518edcff1fd91c116448 |
| nhentai | nhentai | 1.1.1 | VComic-org/venera-comic-source | 1.0.0 | 试跑但不收录 | 版本 1.1.1 未严格高于清单现有版本 1.1.1 | 9c637790f59d072003adbdee32b1336082d58e50e6cfa4f5cd5becde18996129 |
| 极速漫画 | one_kkk | 0.2.0 | zhimouzhou/venera-manga-sources | 1.6.0 | 试跑但不收录 | 版本 0.2.0 未严格高于清单现有版本 2.0.0 | f71e0d2db4c2771915fd3916eefe1d73440f9cc2611829e300e9b920ff9bb569 |
| 腾讯动漫（正版） | qq_comic_official | 2.0.0 | Junkrat9527/venera-sources | 1.6.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、deletecookies、login、loginrequiredmessage、loginwithwebview | 98ce234683ae1141b9f3104e549da0c45391cad41dde0da10fddf4fe404f17fa |
| Rawkuma | rawkuma | 1.1.3 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | f15ad92098c3d54c60436f33c3098febbae84bb1cef8a9eae855f5f990fd0f26 |
| 如漫画 | rumanhua | 2.4.1 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 93e982bd657cea4deedc0f9e785ea1321dff6e46eedb1cb9eb53200961e6f724 |
| SF漫画 | sfacg_manhua | 1.0.2 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 5d9d9c36ea32e270f1aeaea09b69476d3c1cf78f9597d4e67889c660bf2fffa1 |
| 少年ジャンプ＋ | shonen_jump_plus | 1.3.1 | Junkrat9527/venera-sources | 1.2.1 | 试跑但不收录 | 新增凭据能力：authorization | d7cc9e684b14239e3c921d8ce19da7db9343ccf7692093a7d048f21822130f6b |
| 图库漫画 | tuku_cc | 1.0.2 | LX7kM9/venera-configs | 1.4.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 59c79f140dd68c1e848473a17a5916ff52ef009e539cf8a1de94a1b29d4a1b26 |
| W漫画 | wmanhua | 1.0.2 | Junkrat9527/venera-sources | 1.4.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 6e60a7ec42164ec8b4bc3e8dad7fa4500fd43c6a1b65b20f021758f54cc476b5 |
| 野蛮漫画 | yemancomic | 1.3.8 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 42b53d66e34198ec4d1cacb31808e9386ac0392e305016d87c98a703f608c25e |
| 优酷漫画 | ykmh | 1.1.0 | Junkrat9527/venera-sources | 1.4.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | effa08b818616a670bfe5ff5e1abc42e5da925fe767dec86c84d9ea51016e861 |
| 优酷漫画 | ykmh | 1.0.1 | zhimouzhou/venera-manga-sources | 1.4.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.7 | d0eb522a8fe55d322cca2c27c1a8f7e27dd0bf5b24fe80eab9032dead0f8bde6 |
| 再漫画 | zaimanhua | 1.2.6 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：www.zaimanhua.com、zaimanhua.com | ecef4acbb4548e999cda545931cd71f5951a5b9231a10e8f23d04156064279de |
| 再漫画 | zaimanhua | 1.0.3 | zhimouzhou/venera-manga-sources | 1.0.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 2d9e8d071b2cd1cd5b6c5cd5d06716c2f0aa941ebe9da8c9d96c27c1c2a17273 |
| zero搬运网 | zerobyw | 1.2.0 | Junkrat9527/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 348f7334f1ff01af56b1414ac22bd9a5f34203dd22fd103b64976690abcc057a |
| 包子漫画 | source_02_e3ec7f | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 67f2790696e4269db2248dd60b1bb720a68d2790d208ac453e0e3776c3bd249c |
| 再漫画 | source_06_b7b48e | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 2c2f0a2f012cf7e711f5ef67d42ff7072e144e42af9a267ad993b457c15cfd59 |
| 野蛮漫画 | source_08_fa018e | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 98a15cee618b6b10c40784b70ca8d7af12124d0fc044b75230a4da8d045c5478 |
| 顶漫画 | source_09_fe41f7 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | b75c1ac138cd76b1ff09244404b0ccac858ac84d660138443722d2a7e71f7ed4 |
| Buondua图集 | buondua_15_095853 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | cc42e0fe3ce32a6eb4bced85e7d73682e56ac8d616958dbd211d68b79ead152b |
| 绅士会所 | source_16_d622ad | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 398e1fc8e4707b4eb1b0eeae8ae29f6b5c542c0484bc798ef927959d0ebc51ce |
| 4KHD 美图 | 4khd_24_21d7d1 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 726e2c1fb88f09e6d30f81cef6bb91e060124eaeb18f273e7aa6e27b4241f8a2 |
| CosplayTele | cosplaytele_25_190983 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | c1b9db6ef30749caf774d577e5c2a7ac1c66feb0f52226f2a6d47d144098a48d |
| 腾讯漫画 | source_26_c5541c | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | b83b8ba7fea60cea3b38fd8aab61c2841f3ae6fb031453288fd2fd9c9ae4152f |
| SF漫画 | sf_27_eb0a9b | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | ef411add79295e8eadfd2829f59168ceb9c51a9b242c8e2e7d5947405b343190 |
| x漫画-M | x_m_29_6ee1ce | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 新 key 涉及凭据能力：cookie | f24c3be55faf795abfae33ad9908dfc5dface64078e376e60b531762f1a6085b |
| x漫画 | x_30_465fc5 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | d4423cf57ccc22cee5c3f3f26a6143e6d34407f533da6e5f940ff1922794ce33 |
| 漫畫櫃 | source_33_05aedf | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | fe8ba5a2c6aa5856cbd8c0d925cb72c5bce11ef4bb2acc72860337949349b689 |
| 漫画人 | source_35_667a4f | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | bf7ceb95c7581e9d2be88cbccec1f52642310178493a3bd2e04e4dbd2f5f5302 |
| 咚漫 | source_36_d33fb7 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 12015b6a608982e0cac02fcd3b7f883745843fc892eb9c00fbd726e9bb1c6149 |
| 漫漫漫画-M | m_37_824ad0 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 不同 key 指向清单中已有的站点，待核对分区或语言版本 | 957f3f47c90a4e11e88ef02a27bcc3b8638f4fff5f32d578653a7832aaf46920 |
| 极速漫画 | source_39_7cc572 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 1a6eca09cbb922586a5029cad9606a9caf0a9f2a0a35b66c7c3dedf74c661046 |
| 动漫啦 | source_40_5846eb | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 9b389a91ba553446d40bb819620495218afe8f7556f21f690e87f87146f634d8 |
| 动漫屋 | source_41_b0c446 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 60b0dcc6dc6d17246dc396c093d8bb8c1af84d41dc90b3b8f2cc917f3a75fa44 |
| 漫漫漫画 | source_42_481e60 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 53a600b55b9f11a58fd66fe68ccf3f55eef97b909f8f35e7da4cfc8449753aab |
| 漫本 | source_46_ac3286 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 014da8ab9aba586dc33116469b8a869b6c827756185c92f6012a4411c8e2ac1e |
| 咚漫-M | m_47_c0f177 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 不同 key 指向清单中已有的站点，待核对分区或语言版本 | 17b3b3ebe9bcedca86b554ab62881f2c5396c78209b94e4c59fe507061083dd1 |
| 漫画皮 | source_48_074d4f | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 25131c16e19fd2649ba44730cd61b40c11cb30bd34d22d3d7d26da3cfdaa8b2e |
| 漫蛙🌐🔞 | source_56_3ebb0b | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 1bf40998a6ec55a8b4845bc4b2d57908939f4aea5ad4a7fa0135c6fc9836e7d6 |
| 包子漫画cw | cw_57_cc4798 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 6fad2dc6dbc90ebfbc9993b2ca1be598852d3aef8f3d41097e7613c91d453719 |
| 拷贝漫画 | source_61_acb91b | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | ac108c730710ebc57cac9484a39acf6ee1ffd998b7f824601ffbd1d5ad6b8da6 |
| 漫客栈-A | a_62_528fe9 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | c49cd93c6fb31c9973b28e5a310e76cb20016b02041cdc51fe2e01e9bb647448 |
| 無限動漫 | source_64_2e309a | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 8f662b1b1efb6181e3289c5982a9e928bb4b3c70e70db967eb46a0b7961f8664 |
| Mangabz | mangabz_72_18ed08 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 510e1cca571f7f48fdf5341fa85bc628965ae6bb9b5e42debb58ae754d3fd90c |
| 漫画柜 | source_74_9820b5 | 0.2.0 | KadishJoey/venera-json | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | cf2bb25be39f6e66c762a325595cf845f6fd5ab0d297c79bcee24f743e971f5c |
| CCC追漫台 | ccc | 1.0.9 | lldaydayhappy/venera-sources | 1.6.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 68821e76778fc7d66451c66f1ca938b004dae72a07c9aba2a4dcd5c2b83c2fa8 |
| comick | comick | 1.3.0 | lldaydayhappy/venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.3.0 未严格高于清单现有版本 1.3.0 | 8e0edfbe706646ee756c35801a6f39aa26368262dd92f8b5b698538fdd906266 |
| ehentai | ehentai | 1.2.4 | lldaydayhappy/venera-sources | 1.5.3 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 1e19caed88cd1c09c3d9baaad22c3928b46dd1efde40b0a521248a81f98e01eb |
| GoDa漫画 | goda | 1.2.4 | lldaydayhappy/venera-sources | 1.4.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 25ed744668e4c503383d69345ffe02212123b0829e02758f9d41e22b258c54ad |
| hitomi.la | hitomi | 2.0.0 | lldaydayhappy/venera-sources | 1.4.6 | 试跑但不收录 | 新增主机名：ltn.gold-usergeneratedcontent.net、raw.githubusercontent.com、tn.gold-usergeneratedcontent.net | 1e4fe1b71f1aacfbe6d400a857dac9067a5d8fc952e1b537ba613b470fefaa02 |
| Komiic | Komiic | 1.8.3 | lldaydayhappy/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | c3c7b496f1a2aadb46ea5533f260bb59b3066e0781037c774b747c8ad60659d6 |
| Lanraragi | lanraragi | 1.2.3 | lldaydayhappy/venera-sources | 1.4.0 | 试跑但不收录 | 新增主机名：127.0.0.1、raw.githubusercontent.com | a0af5f4cfbcb3bf4a2e8f0f3f562c4ab388b92fafc61d27705b8ee6bf8dc44ac |
| MangaDex | manga_dex | 1.9.4 | lldaydayhappy/venera-sources | 1.4.0 | 试跑但不收录 | 新增凭据能力：accesstoken、authorization、cookie、loginrequiredmessage、refreshtoken | bbe7c01bd52b93d8d06d5ae200ed0922e62b73fc1f9f23806e12ac9e0d346a92 |
| MYCOMIC | mycomic | 1.1.1 | lldaydayhappy/venera-sources | 1.4.6 | 试跑但不收录 | 版本 1.1.1 未严格高于清单现有版本 1.2.0 | 87f5eee07a9f3b0f557e7068c2974569ed282ccd177898fb5022e098b2b0bf08 |
| nhentai | nhentai | 2.0.0 | lldaydayhappy/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：i.nhentai.net、raw.githubusercontent.com、t.nhentai.net | 6b820fcfd9e630f5570db8f73cb12df7d31f90839b65f7a651dbb78c20942f47 |
| カドコミ | comic_walker | 1.3.2 | lldaydayhappy/venera-sources | 1.6.0 | 试跑但不收录 | 新增主机名：comic-walker.com、raw.githubusercontent.com | e8472140e23eedf0c7982720f51db5856d3435f96aecba1e71dcf7f059a1d690 |
| 优酷漫画 | ykmh | 1.1.0 | lldaydayhappy/venera-sources | 1.4.0 | 自动收录 | 1.0.7 → 1.1.0，未新增主机名 | 0ed9c70e032c196278b6cea85b5a84fdfcadbcaa6fa73045e7b67cc887db43b4 |
| 再漫画 | zaimanhua | 1.2.6 | lldaydayhappy/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com、www.zaimanhua.com、zaimanhua.com | 6c56e987c5b07eb6aed724026b17163607ad03440ac5973f051db0238dfcc967 |
| 包子漫画 | baozi | 1.2.1 | lldaydayhappy/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：as2.baozimh.com、cn.baozimhcn.com、cn.bzmgcn.com、cn.dinnerku.com、cn.kukuc.co、cn.twmanga.com、cn.webmota.com、s1.bzcdn.net、s2.bzcdn.net、static-tw.bzmgcn.com、tw.baozimhcn.com、tw.bzmgcn.com、tw.dinnerku.com、tw.kukuc.co、tw.twmanga.com、tw.webmota.com | fd34a872c0b0f3a43d0d8af09037933953e1782febe0b09cca005fb98e627ebf |
| 少年ジャンプ＋ | shonen_jump_plus | 1.3.1 | lldaydayhappy/venera-sources | 1.2.1 | 试跑但不收录 | 新增凭据能力：authorization | 42659ead9e657a2a7fce6512d2d15ce5f287568935bcd781d206a87124e38541 |
| 拷贝漫画 | copy_manga | 2.3.1 | lldaydayhappy/venera-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 9f248fb4b64da891b5e7ca79b5bb534cc2f95963997b908ae0689c2cf50a53c8 |
| 漫画1234 | mh1234 | 1.4.3 | lldaydayhappy/venera-sources | 1.4.0 | 试跑但不收录 | 新增主机名：hqread.cc、m.wmh1234.com、mh1234.com、raw.githubusercontent.com、reader.hqread.cc、wmh1234.com、www.wmh1234.com | a3d42dc2ddd3cdbafbc6b4515426b6e9102e4dc7222433b91aa5335bd2d7874f |
| 漫画人 | manhuaren | 2.0.0 | lldaydayhappy/venera-sources | 1.6.0 | 自动收录 | 1.0.1 → 2.0.0，未新增主机名 | cd6b7666ce1f410e87700bc6f5fe9b7c926b8133b8e5ba492aa12e321ed87c80 |
| 漫画柜 | ManHuaGui | 1.2.3 | lldaydayhappy/venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.2.3 未严格高于清单现有版本 1.2.3 | bed4e1425b3582701aa22a39e31496098e5ed8885226991192718291360095ae |
| 漫蛙吧 | manwaba | 1.1.3 | lldaydayhappy/venera-sources | 1.6.0 | 试跑但不收录 | 版本 1.1.3 未严格高于清单现有版本 1.1.3 | b4ac8ca05644f74e4c09a693a09ea001fb094e1a9091b79f76c1bcb5faf22058 |
| 爱看漫 | ikmmh | 3.0.1 | lldaydayhappy/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 05a9cab20abab530f10520c8b63049e106e54fd4d8ba180793929976d3751bc3 |
| 禁漫天堂 | jm | 1.4.3 | lldaydayhappy/venera-sources | 1.5.0 | 试跑但不收录 | 版本 1.4.3 未严格高于清单现有版本 1.9.3 | 3c56d13955c083fa454f96a0dd5b532994289313ae8a76bedc35cc6b058d0c92 |
| 源更新提醒 | update_notice | 1.1.0 | LX7kM9/venera-configs | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | e548c815217f123586faa5bd67a0f30d381f91d65dedef3bc074b5a750d923a1 |
| 测试源 | test | 1.0.0 | LX7kM9/venera-configs | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | c2d96007e3f40f28ff1810228d35fb624b1354503cfb1fdedaa7d49ef1a3ce3e |
| 瓜子漫画 | guazimanhua | 1.0.4 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 07aaf9e53940358eab902e47f7971980b699a09aa4104176fa9bb9d1b656f6ed |
| 动漫啦 | dongman_la | 1.0.6 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 56989eb9acd1cf21a44cde3ddb1726a69dbafaa115b25e1a2a63736f0ebc8d44 |
| 腾讯动漫（正版） | qq_comic_official | 2.1.0 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、deletecookies、login、loginrequiredmessage、loginsuccess、loginsuccessmarker、loginwithwebview | 7928269b233f47711c04cd6757554585e45aec9ad6e04eca86fe35cacb1ad068 |
| 如漫画 | rumanhua | 2.4.2 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 9d9ada706f965a6da4c36588d50827a8ef37d3c47c989f993e991e08994787d7 |
| 飞翔漫画 | ffppt | 1.1.1 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net、dmlimg.youjieke.host | 7062f22dcdb2b0147d31edfeca018c7c1ead1ad2c337fe03836c923e4ab6d543 |
| 来漫画（分流） | laimanhua_split | 1.2.2 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 9874de436f3ee50db72543c53ad47a5375401791daf89f1f6542d485b6ae6c03 |
| W漫画 | wmanhua | 1.0.4 | LX7kM9/venera-configs | 1.4.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 9855fb12c571198fae84c9a6b365680b596459654f2cdc8faacee847c8bf255e |
| 爱看漫 | ikmmh | 3.0.2 | LX7kM9/venera-configs | 1.0.0 | 自动收录 | 1.0.6 → 3.0.2，未新增主机名 | ae24872f84480acb3ca0ca8683fa32e6bb230632a04b00f2ca480ecfb077c443 |
| 哔哩漫画 | bilimanga | 2.4.7 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：127.0.0.1、cdn.jsdelivr.net、f-droid.org、images.weserv.nl、wsrv.nl、www.bilicomic.net | aa533abb4b31c7391fc0d193b210290f56187727fce2f5a4ceb2d4a4e228bbc7 |
| 51漫画 | manga51 | 1.3.0 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | c02ee18f652724a534d19e5d7206dcf855d43f1768356820caaa6974666a7b10 |
| NoyManga | noymanga | 1.1.6 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 2917b22ca6b78778d7c5761d27b001324475f54ba3548abfc4c8b00c32321381 |
| 优酷漫画 | ykmh | 1.2.0 | LX7kM9/venera-configs | 1.4.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net、js.haotuyuk.top | fbd0c34abd226cc98980aa3bfb633012f42f8fb90bade985312bb1889358c725 |
| 动漫屋 | dm5 | 2.0.5 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 版本 2.0.5 未严格高于清单现有版本 7.0.3 | f1082766eade7d5acea8156b19430499fc1f8004408b9dfd4964dcad03f7fcbd |
| Mangabz | mangabz | 1.0.3 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net、image.mangabz.com | 06aeb01ff5b8ef3be44e36da8f3c4242d80bcdb13581d730191069a735fefc59 |
| MangaDex | manga_dex | 1.9.9 | LX7kM9/venera-configs | 1.4.0 | 试跑但不收录 | 新增凭据能力：accesstoken、authorization、loginrequiredmessage、refreshtoken | 3062fc802122a9f346caffce964e6e60eeb0f2a40ba3cae36c53ea805d757fb8 |
| 311漫画 | s311_com | 1.2.0 | LX7kM9/venera-configs | 1.2.2 | 试跑但不收录 | 版本 1.2.0 未严格高于清单现有版本 1.2.0 | 7de2d08ef245b7cb756b5f6500b1c6f1f84733f4211c09f525666e8de4321746 |
| 好看漫画 | haokan_txt | 1.0.4 | LX7kM9/venera-configs | 1.2.2 | 试跑但不收录 | 版本 1.0.4 未严格高于清单现有版本 1.0.4 | 04bfdfb5fd06f5e29c340253cc5c78e5c5f1a47d65766d920b841ea41e5cb53d |
| Xiutaku | xiutaku | 1.1.0 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 版本 1.1.0 未严格高于清单现有版本 1.1.0 | 238fe1fcbd3f20fed1b73c20f253fd071e164c2a658fff719941dd8f73d7398b |
| vomic | vomic | 1.2.2 | LX7kM9/venera-configs | 1.5.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 3f76b21647489337c897bb473dedf910ad8ab486ef6b4400071e9585b120e5fb |
| 思思漫画 | sisimanhua | 2.7.0 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 189b8656d816de05b70f07b71da6a593dec6280e054405aeacbfa5c001a6c065 |
| サンデーうぇぶり | sunday_webry | 1.0.1 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | b7b5303abd2e69ff690b0f546d3f3a498b46702b81b545f2076a79014730c800 |
| 栗子漫画 | lizimh | 1.2.5 | LX7kM9/venera-configs | 1.2.2 | 试跑但不收录 | 版本 1.2.5 未严格高于清单现有版本 2.33.27 | e74d575e452cd5ce5cef2a865535ee7b69c571a9d1e5fb6bca8631650f2f64e5 |
| 90漫画 | mh90 | 0.3.9 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 0a3a000f7bedeee8055017ed4d1170326626582fe7dc544d8872725f7ce89fd1 |
| 大魔兔 | damotu | 0.7.1 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 版本 0.7.1 未严格高于清单现有版本 1.0.0 | d2a221a509f36fdad9b2a1a0e4109b6deb8055259e9519bc48864cadce6295cc |
| 爱飒漫画 | isamanhua | 1.1.4 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | 3205e39afeac75b1a083dbbe0ca122bdb4798985dc1f0b7b0cb91f7c18b9d374 |
| 读漫屋 | dumanwu | 17.0.0 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | e40316a78fbd717508fd6d7a1d7b8a6dd3e10254a84ada3880c04c0669182183 |
| 《崩坏3》IP站 | bh3 | 1.0.2 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 版本 1.0.2 未严格高于清单现有版本 1.0.2 | 6ad665e58cdc3a8fa59e02015a08986a9cd576c956694fe2f0e715c620576505 |
| Comic Fury 中文 | comicfury | 1.0.0 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 424c3e3988a5a5083540b94fa33116528cb786c0554a6392dedb8d70f08d4469 |
| GlobalComix 中文 | globalcomix | 1.0.0 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 新 key 涉及凭据能力：cookie | 526e4cbe521304ec12c1630cdd0ad4a01718cb0869c34cb8182f474c85820a2c |
| 快看漫画 | kuaikanmanhua | 1.0.0 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | c288897cfeaa5bf0a559632a3f9062d75a27735da615f09d9614058f9d97809b |
| 漫画社 | manhuashe | 1.0.2 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | f9be4e7025c545ed943924c5b18a872a042ffc4693dbcb9e1942fec5cb320f2f |
| 漫画屋 | manhuawu | 1.0.1 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 4e0cb11fbfc11d7806207e766975da478183422aab75eaebd8bedd092bcb6e40 |
| 漫画160 | mh160 | 1.0.0 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | a558064792e310a573662699bb31c664d9a275d0cb6977beca58e252671e5ec9 |
| 米卡插画 | mikagogo | 1.0.0 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | f7f9d5a98833949f086a342a1e35a69c194ae7cf69afec932e4845c4afaa647d |
| NamiComi 中文 | namicomi | 1.0.0 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 33d61a5ad8a096741fbc71ab121e71afba71f3b7227cf7dd5450181a02adc329 |
| 六漫画 | sixmh | 1.0.1 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | fc8e6634a2d18e0ae9c25fa5574a56aad9db83db9132c8b995b01303ecad2bd7 |
| 泰拉记事社 | terrahistoricus | 1.0.1 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.1 | 31c892dc52d96abd51fb374979ad94993baafe10e91896a64f3b53d013e975be |
| Toomics 玩漫（繁中） | toomics | 1.0.0 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 717c23554644f65a2986b298931779b8cdad21715fd9bd74f7e6f80d36ef2082 |
| xkcd 中文 | xkcd | 1.0.2 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 版本 1.0.2 未严格高于清单现有版本 1.0.2 | c3d3c183e9ce9c8893791710a4e55cd72c2fc2cca7788b35d592e7274b6a7269 |
| 杂志迷 | zazhimi | 1.0.2 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 版本 1.0.2 未严格高于清单现有版本 1.0.2 | ec3bcc1ddc55d98e3094055f2a5989532f606477d8adfd28bd881f35a98fab7a |
| SoraRaw | soraraw | 1.1.0 | LX7kM9/venera-configs | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 5fdd41682311a3495a522e892819ad80209f2df4b40d95361a3ce08cf5d498e8 |
| 92漫画 | mh92 | 2.3.0 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | b1bdba83c70a5b60247944d4a6d55785462da9db1c284c3b21dd8f351c5d9c44 |
| ACGN漫画 | acgncc | 1.5.0 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 不同 key 指向清单中已有的站点，待核对分区或语言版本 | 11487c0b409fa009aaf50c97ec5bd71b8f728d92ab3e39826b81af998f67b6c7 |
| 顶漫画 | dingmanhua | 1.8.2 | LX7kM9/venera-configs | 1.0.0 | 自动收录 | 1.0.5 → 1.8.2，未新增主机名 | a28e0791774440b1f03b0afb31ccdd7a5c66e293489b953bd5c4cb92e2bdc281 |
| 国漫网 | guomanwang | 2.2.0 | LX7kM9/venera-configs | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | a2f0094fc2cbfca90fc9e77665084015dcd3bdaddb7433131800a981879661e8 |
| 包子漫画 | baozi | 1.2.6 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：as2.baozimh.com、cdn.jsdelivr.net、cn.baozimhcn.com、cn.bzmgcn.com、cn.dinnerku.com、cn.kukuc.co、cn.twmanga.com、cn.webmota.com、cnbzmg.com、dzmanga.com、s1.bzcdn.net、s2.bzcdn.net、static-tw.bzmgcn.com、tw.baozimhcn.com、tw.bzmgcn.com、tw.dinnerku.com、tw.kukuc.co、tw.twmanga.com、tw.webmota.com、twbzmg.com | 1d7b108c51ad63a56641b9e22e3fc3f825c5509a369103552212995ca4b1ae36 |
| 再漫画 | zaimanhua | 1.3.3 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：m.zaimanhua.com、www.zaimanhua.com、zaimanhua.com | a377c1d81bd7f3ac70cf08655da4d39530bb3223bad954a54c0bba4948d4b6b6 |
| 漫画人 | manhuaren | 2.0.1 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | a13a85540e57ee3ae4a8ccdcf0f4c83fd8d396dd678afa04ba5dc0260533e70e |
| NonHentai | nonhentai | 1.4.0 | LX7kM9/venera-configs | 1.5.3 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、deletecookies、getcookies、login、loginwithcookies、loginwithwebview、setcookies | 36bce9db637fd705379399cacd0c927e8c0f962fcbcef54aa0b2c052d6458a93 |
| CCC追漫台 | ccc | 1.0.9 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 42a220ca017e01b5cd45d53ec9f70e3a20b8453f0c68870f42de7762a4ffe95b |
| Lanraragi | lanraragi | 1.3.1 | LX7kM9/venera-configs | 1.4.0 | 试跑但不收录 | 新增主机名：127.0.0.1 | 8ba7bc8197d13076244692ef8058b59ddd7ed2ecfa7ca4a7f82959d9cb43d8d2 |
| Non禁天堂 | nonjm | 1.9.6 | LX7kM9/venera-configs | 1.16.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、authorization、cookie、deletecookies、login、password | b0fa2b806c6b0f9d45f668ee06ea7ea404e970661514c64e16e7fd84997fdf29 |
| 漫画狗 | dogemanga | 1.0.6 | LX7kM9/venera-configs | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | f823b84756dc7048dda5c280fce381fcd4f2ae408f76fe5d983582652b39c557 |
| Project Gutenberg | project_gutenberg | 5.0.0 | LX7kM9/venera-configs | 1.6.3 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 0b6e3d9c10acd166be0e59a649be68fc7f05855998f21e1b7a7d83ad2507dca4 |
| 美图公社 | tooopen | 1.0.6 | LX7kM9/venera-configs | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | b07ef825a30055873ebd386daa7f6a4732f7a7d5b197bbc93693b87e383422d3 |
| 美图乐 | meitula | 1.0.8 | LX7kM9/venera-configs | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 2a330215eec93051cae7faa26ab79b06e3bd322122492597d78ca3564801c34c |
| zero搬运网 | zerobyw | 1.2.0 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 4cc6a768c02333b851ba9427f2897a69af4ed6a8f17adb1de7baf20a66cffa81 |
| 拷贝漫画 | copy_manga | 2.4.0 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | ead40dd8254e79a837449e5548fd2c1b32c6e91d6f6f20db34207863691aaf80 |
| Komiic | Komiic | 1.8.3 | LX7kM9/venera-configs | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | cbb3ac23c4389fb73c341bd14d169c011a81913957fa284e321a86df513ebc8f |
| Pixiv | pixiv | 1.9.6 | LX7kM9/venera-configs | 1.6.0 | 自动收录 | 1.9.0 → 1.9.6，未新增主机名 | 896e14af63537b25f87b2e6aea6847f6b78f737e918384da4765d875e6b410e1 |
| yande.re | yandere | 5.0.0 | LX7kM9/venera-configs | 1.6.0 | 自动收录 | 4.9.3 → 5.0.0，未新增主机名 | 97caee8a010ae57a553642a95cba56e90b221023ebdad6b5bf5abb794cc124b8 |
| 轻小说文库 | wenku8 | 2.4.1 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 新 key 涉及凭据能力：account、deletecookies、getcookies、login、login_page、loginkeep、password | b2e46a8fee35e575dae429fcbaafb9d87f09de944900e910a3484936760ae1a8 |
| 轻小说机翻机器人 | novelia | 1.1.4 | LX7kM9/venera-configs | 1.6.3 | 试跑但不收录 | 新 key 涉及凭据能力：account、authorization、login、password、refreshtoken | 8e4dab3082c9f8983915941dae612c3eea93d020bfdf785e860f4c3cd0b0d451 |
| 少年ジャンプ＋ | shonen_jump_plus | 1.4.0 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | b7a3564421242b44a7004ece5bdc439624a97b840a31a55d581e1cf8cbdd1b74 |
| カドコミ | comic_walker | 1.3.2 | LX7kM9/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：comic-walker.com | 342c1d84bebeed6a118878e4ef71f82e21780c32b1ae80c15df48a306932a6ff |
| 百合会 | baihehui | 1.0.1 | Magentadots/venera-configs | 1.4.0 | 试跑但不收录 | 同 key 有更高版本的候选 1.0.2 | a8ee1645dbe486e6bcda2309b729873ed2557675226b908604cf07b6dca229c9 |
| 包子漫画 | baozi | 1.2.0 | Magentadots/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：baozimh.com、cdn.jsdelivr.net、cn.baozimh.com、www.baozimh.com | e548cdfaaa2810dbf6c2b007310b15186d6b2fca39927b30ff592fa2cce71cb5 |
| 拷贝漫画 | copy_manga | 1.6.1 | Magentadots/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | b352baa7ce4da19aca93b197f1cebcadf1a739723cce5f8bff1f74b94554ea60 |
| 拷贝漫画M | copy_manga_multi_accounts | 1.4.2 | Magentadots/venera-configs | 1.6.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | d70f680003d13e1c53155804a7e4014334d52feef47345432829c7aef09e2077 |
| 动漫屋 | dm5 | 7.0.1 | Magentadots/venera-configs | 1.6.0 | 试跑但不收录 | 版本 7.0.1 未严格高于清单现有版本 7.0.3 | 6cac096e047489fdd3d44929f203b860e2b9acb05b4665a0f3c242392703766b |
| ehentai | ehentai | 1.2.1 | Magentadots/venera-configs | 1.5.3 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 1f5e477c32060e2d52a0bd19348bfac53a7f6c8c1962ea086130fcb46f6bf623 |
| 嗨皮漫画 | happy | 1.0.1 | Magentadots/venera-configs | 1.6.0 | 自动收录 | 1.0.0 → 1.0.1，未新增主机名 | 106ac09e4c0582d3a32906976a325598671a41151b744c020f7d49641dce0ebd |
| hitomi.la | hitomi | 1.1.3 | Magentadots/venera-configs | 1.4.6 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | fc8463aed012b4ad2eef03f04768c67b8e037ac8047197be15097ba46c07280e |
| 热辣漫画 | hot_manga | 1.0.1 | Magentadots/venera-configs | 1.6.0 | 试跑但不收录 | 本仓库自建维护的源，不自动替换 | 53c6c18fa86700615237916a7a24738111e31ce76e273bd3ce9a66d707ce6596 |
| 爱看漫 | ikmmh | 1.0.7 | Magentadots/venera-configs | 1.0.0 | 试跑但不收录 | 同 key 有更高版本的候选 3.0.2 | 576ec4b1f0a34938d6eac7f026d098b1619237164cd7d7d1dd55b509103f15e7 |
| 禁漫天堂 | jm | 1.4.3 | Magentadots/venera-configs | 1.5.0 | 试跑但不收录 | 版本 1.4.3 未严格高于清单现有版本 1.9.3 | 570b58fb26a794d284c31e054416a090413e59ed396555adc54b1b0f3ee7b376 |
| Kavita | kavita | 1.0.1 | Magentadots/venera-configs | 1.4.0 | 自动收录 | 1.0.0 → 1.0.1，未新增主机名 | 3c48f1f2db7c28ff8a1f837f9172903660b5b0c1f215f1ee0ebd806750ba77f7 |
| Komga | komga | 1.0.1 | Magentadots/venera-configs | 1.4.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 5b2307d8ec90f96e255ba34c14ad214e51706a3b46fa66faaee9735434da72e0 |
| Komiic | Komiic | 1.0.7 | Magentadots/venera-configs | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 7c493973cab70ad0b14a491a2aab864056e553e33e52c31a381799fe11300e17 |
| 漫画柜 | ManHuaGui | 1.2.2 | Magentadots/venera-configs | 1.4.0 | 试跑但不收录 | 版本 1.2.2 未严格高于清单现有版本 1.2.3 | 2f72de4c3de11499f3349af0f746cd966d31a116f8d84e7a29779c0885e1a5fe |
| 香蕉漫画 | manhuauo_banana_v2 | 1.0.4 | Magentadots/venera-configs | 1.0.0 | 自动收录 | 1.0.3 → 1.0.4，未新增主机名 | 1c40729e769ccc048f342498dd0fe5c844432b63d50de4d0db3df076370a17d6 |
| 漫蛙吧 | manwaba | 1.1.4 | Magentadots/venera-configs | 1.6.0 | 自动收录 | 1.1.3 → 1.1.4，未新增主机名 | 2ccbfb1ef6f39bc0c7e99a823a2d1155716e7d674cd35bac231a56921e94a1d1 |
| 漫画1234 | mh1234 | 1.0.1 | Magentadots/venera-configs | 1.4.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | f42f010f235cf552f2946f2300cdfc5851f7a71c155205a7e7f2e4ce32b25902 |
| 18漫画 | mh18 | 1.0.1 | Magentadots/venera-configs | 1.4.0 | 自动收录 | 1.0.0 → 1.0.1，未新增主机名 | 23dda487981425af402c3a536f920d9e6b70aedcd1f74cde6383338ce6ecfb53 |
| 漫小肆 | mxs | 1.0.1 | Magentadots/venera-configs | 1.5.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | fdc2d8453aa2915fb027ff1cb38e3210f12d103196d87a28917026947d869ec8 |
| MYCOMIC | mycomic | 1.1.2 | Magentadots/venera-configs | 1.4.6 | 试跑但不收录 | 版本 1.1.2 未严格高于清单现有版本 1.2.0 | 0ff55d097b96f5d567436826943319c8538b65d4b866de1b36cc69f90892e117 |
| Picacg | picacg | 1.0.7 | Magentadots/venera-configs | 1.0.0 | 自动收录 | 1.0.6 → 1.0.7，未新增主机名 | b34ec3ee1cfda521d1995466fb49d370e2e23af045227d24c8b9d27b5b1e8b9e |
| 如漫画 | rumanhua_fixed_v15 | 1.2.6 | n3114576614-cell/N_venera_source | 1.0.0 | 试跑但不收录 | 版本 1.2.6 未严格高于清单现有版本 1.2.8 | bf5b4c9becfbee456bfc02c2cc0851aedb6bde63a568564954208e27d455eec7 |
| 少年ジャンプ＋ | shonen_jump_plus | 1.1.2 | Magentadots/venera-configs | 1.2.1 | 试跑但不收录 | 版本 1.1.2 未严格高于清单现有版本 1.2.0 | 2851cc1c51e7f0629cd5612f81ec5de6061bf6fccf4e5776435c6975ef387f1f |
| 优酷漫画 (修复版) | ykmh | 1.0.7 | Magentadots/venera-configs | 1.4.0 | 试跑但不收录 | 版本 1.0.7 未严格高于清单现有版本 1.0.7 | 6c61be0f942afc5fa4798479f3d913b7b9bb47da8116e4cea53dfbfec2732e96 |
| 优酷漫画 (修复版) | ykmh | 1.0.7 | Magentadots/venera-configs | 1.4.0 | 试跑但不收录 | 版本 1.0.7 未严格高于清单现有版本 1.0.7 | 08613616a806f0e58a10fe2f0d7b05ac6c9bd7947e6d72f57a6e07ed1b91a041 |
| 再漫画 | zaimanhua | 1.0.3 | Magentadots/venera-configs | 1.0.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | fba4d1b36b85cb03e0517a0f84ca209f1fd04ff7646f859d33cc76411af7425c |
| 漫画源聚合与全量导入器 | sources_hub | 1.0.0 | Magentadots/venera-configs | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 7b55eb6a9c010618b3265862d89359152d443de33b13fc2c994e04507fd7a850 |
| 拷贝漫画 | copy_manga | 1.4.4 | maplessovo/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | d6f574c13a37a262d90d964305bf4e86fe9f8454206c1bf0528a0ff868502a0e |
| 包子漫画 | baozi | 1.1.10 | maplessovo/venera-configs | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net | b317e8b08b33db6a18f5216cf9012fec19af63528d30b5472af6b28e712f5d1d |
| zero搬运网 | zerobyw33 | 1.0.3 | maplessovo/venera-configs | 1.6.0 | 试跑但不收录 | 版本 1.0.3 未严格高于清单现有版本 1.2.0 | bf72c59f97acd82c6d7bf07a41ed6b6b538e2d4f65e44221db917588031fbded |
| 禁漫天堂 | jm | 1.4.1 | maplessovo/venera-configs | 1.5.0 | 试跑但不收录 | 版本 1.4.1 未严格高于清单现有版本 1.9.3 | b11273a9bab54a07a2e2296fac839d25d27cdbd0d15c473c779ce8ef94916be8 |
| 少年ジャンプ＋ | shonen_jump_plus | 1.2.0 | maplessovo/venera-configs | 1.2.1 | 试跑但不收录 | 版本 1.2.0 未严格高于清单现有版本 1.2.0 | f8ae55635af3fb49cfa424053f948169c317a8b131df3eabbacb9edab69d284d |
| 优酷漫画 | ykmh | 1.0.1 | maplessovo/venera-configs | 1.4.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.7 | 4d561e93dfc9641b07d69af171afaff916f5381bfde9ce1b5fb5406cfedeb300 |
| 漫蛙吧 | manwaba | 1.0.6 | maplessovo/venera-configs | 1.4.0 | 试跑但不收录 | 版本 1.0.6 未严格高于清单现有版本 1.1.3 | 5f0fc881d755d3f1dbef576fe1dd95cf536e211e61ab34e8cfe48303eba267b9 |
| カドコミ | comic_walker | 1.0.2 | maplessovo/venera-configs | 1.6.0 | 试跑但不收录 | 同 key 有更高版本的候选 1.1.0 | c1ac850a7273bb8b2f9aebb995192f33eb85c9f043e36ab9821a5bdc01346e78 |
| 漫画1234 | mh1234 | 2.0.2 | maplessovo/venera-configs | 1.6.0 | 试跑但不收录 | 新增主机名：m.wmh1234.com、reader.hqread.cc、wmh1234.com、www.wmh1234.com | 0b46486c286186793bae97a926ef3d0446d9e02d6b024f3151dd342346ff16fa |
| GoDa漫画 | goda | 1.2.2 | maplessovo/venera-configs | 1.4.0 | 试跑但不收录 | 同 key 有更高版本的候选 1.2.4 | 31646bf9e47c9a218b1e038a509a16adc2fcbacfb2281720bf8b196a05c342db |
| 18漫画 | mh18 | 1.0.1 | maplessovo/venera-configs | 1.4.0 | 试跑但不收录 | 新增凭据能力：account、deletecookies、loginwithwebview | aa01d8e4a7b85d2e1d3eb91195f5dc0b51e50e7ea656f695ab7c3594a4170d1a |
| MYCOMIC | mycomic | 1.1.1 | maplessovo/venera-configs | 1.4.6 | 试跑但不收录 | 版本 1.1.1 未严格高于清单现有版本 1.2.0 | dd3bd7056c26cf800e3dfa8d1ec1a4913af63e9d9575c3b603d1b8f5d61a0120 |
| CosplayTele | cosplaytele | 1.0.4 | maplessovo/venera-configs | 1.4.6 | 试跑但不收录 | 版本 1.0.4 未严格高于清单现有版本 1.7.0 | d6c091afe1b840a1d68bbd212f228a59c3a07653741fbce2893869505796909f |
| 百合会 | baihehui | 1.0.2 | maplessovo/venera-configs | 1.4.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 468084be3cc6d5959f9d0a5b8336d1b12b36dffdd563043b99848e271dfc74a4 |
| 鸟鸟韩漫 | nnhanman | 1.1.1 | meaninglesslyy/venera-config | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 41b72c230bf6336f67cd99002beca4032be3023cb43ab982288cad29574554a1 |
| FoamGirl | foamgirl | 1.2.2 | meaninglesslyy/venera-config | 1.6.0 | 自动收录 | 1.2.1 → 1.2.2，未新增主机名 | e69074a5204c2f03532f37b85a2f3056bc6a17fe3d616a1a9cfacd51539fadf1 |
| Xiutaku | xiutaku | 1.2.0 | meaninglesslyy/venera-config | 1.6.0 | 自动收录 | 1.1.0 → 1.2.0，未新增主机名 | c4f8273a0aea7bc7d7585cc3b3cbc5d99e0cc3f8775a939dd2cf6b042815c612 |
| 绅士会所 | hentaiclub | 1.0.1 | meaninglesslyy/venera-config | 1.6.0 | 自动收录 | 1.0.0 → 1.0.1，未新增主机名 | 20acc17ba134a94094f9a57ca1c524d9e54ffbe6301bbd880d48f8b1fbe20ef8 |
| Everia Club | everiaclub | 1.1.0 | meaninglesslyy/venera-config | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | c93c0d36386bcc781d7edadb27a88c81f4d18c0c1c806ee778206a45cbdd31b4 |
| 美女图库 | pic12345 | 1.0.1 | meaninglesslyy/venera-config | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | bd1902405a618cd93132674566f9c8885fbf1b2fcaa9101177107e6449ea5165 |
| CosBlay | cosblay | 1.0.0 | meaninglesslyy/venera-config | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | b90e424a9b85056d234b340dc1ac02bfe11b3abf07ace4e5424c2d1d522be50e |
| 香蕉漫画｜仅外部入口 | banana_external | 1.0.0 | Meloon-dr/venera-sources | 1.16.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 164c97511925503496ca1072f21b2d4cb7bd36cf5ad74dc8b52141010ef87529 |
| 包子漫画｜仅外部入口 | baozi_external | 1.0.0 | Meloon-dr/venera-sources | 1.16.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 27f1e31e78a06be99888aefe5c608e28ff45aa7478d7ae979df6878f8c716d82 |
| 动漫屋 | dm5_comics | 0.2.2 | Meloon-dr/venera-sources | 1.16.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | f40677fdcd9f50868dec7604ce926f96054c4c8b5f521b2d6e6473a6b2a33660 |
| 次元狗｜仅外部入口 | acgndog_external | 1.0.0 | Meloon-dr/venera-sources | 1.16.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | e772c17ef8c5146f26b41fcec432487e3de7041513df54c5367d168e21ff7a8b |
| 漫画迷｜仅外部入口 | manhuade_external | 1.0.0 | Meloon-dr/venera-sources | 1.16.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 57ed6aace262e17c7b4d55ef5b17ec2cd6f8c7486cc82f7cce3a5e5a9001ec4d |
| X漫画 | xmanhua_comics | 0.2.2 | Meloon-dr/venera-sources | 1.16.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | f0c44336e60ff75bed25c5022401cabe7ca58e6546bc244bfed7ea88c28e4b02 |
| H次元｜仅外部入口 | hciyuan_external | 1.0.0 | Meloon-dr/venera-sources | 1.16.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 923da4c189970625cce174c7c16ef5732aaa3a57693bb92c500e9a77da38b6f4 |
| 污污漫画｜仅外部入口（18+） | comicbox_external | 1.0.0 | Meloon-dr/venera-sources | 1.16.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | eddd1c834ec3a4baea59be68589657424eff61f45de8fc778cf2d399d0945ef8 |
| Fantia（个人订阅） | fantia_personal | 0.1.2 | MQ9Reaper/venera-personal-sources | 1.6.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、credentials、deletecookies、getcookies、loginwithcookies、setcookies | 53ed0f543cb49388572264a145faefd423ccbb871cf937f07b07bc010299b29a |
| FANBOX（个人订阅） | fanbox_personal | 0.1.1 | MQ9Reaper/venera-personal-sources | 1.6.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、credentials、deletecookies、getcookies、login、loginwithcookies、loginwithwebview、setcookies | 1556d3a02fbf77ded1c46d68044d16c2a0bbf7b0d893f76d990a189d29f57ffe |
| 嗶哩漫畫 | bilimanga | 1.1.0 | n3114576614-cell/N_venera_source | 1.6.0 | 试跑但不收录 | 版本 1.1.0 未严格高于清单现有版本 1.1.7 | 0be6c0a5f3bcee229990c90e820f2ec410443d4e0d00dbf01a00155e1eb292f5 |
| 动漫屋 | dm5 | 7.0.0 | n3114576614-cell/N_venera_source | 1.6.0 | 试跑但不收录 | 版本 7.0.0 未严格高于清单现有版本 7.0.3 | 23908d87f455e3d09025ea450a2bf82eafb5a0ae0b9c3eceddb03207abbc7241 |
| zero搬运网 | zerobyw33 | 1.1.0 | n3114576614-cell/N_venera_source | 1.6.0 | 试跑但不收录 | 版本 1.1.0 未严格高于清单现有版本 1.2.0 | 534e23e43bb016cecb0988e11651da049f39e2a4d1ffa7cd4498c8695fde95ca |
| 包子漫画 | baozi | 1.1.8 | nightcat3254/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：cdn.jsdelivr.net、github.com | 67950535d7d8b085a61ef1d5a605c6010cda66e22de35e31a5e01d13d18db7ca |
| 拷贝漫画 | copy_manga | 1.4.4 | nightcat3254/venera-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 962506c70015b4e82ca3edf4b9e6bb6d69f979c5da6f26d6f2592039ebc78921 |
| 禁漫天堂 | jm | 1.4.1 | nightcat3254/venera-sources | 1.5.0 | 试跑但不收录 | 版本 1.4.1 未严格高于清单现有版本 1.9.3 | 1cba69d8671c1420d6c404463544cde742ccc2ad75772a22354d75be2ee5811f |
| MangaDex | manga_dex | 1.2.1 | nightcat3254/venera-sources | 1.6.0 | 自动收录 | 1.2.0 → 1.2.1，未新增主机名 | f9184fd626db3406b4614832e21c877194d76e0e035993f129c7fa8e192624f2 |
| 再漫画 | zaimanhua | 1.0.3 | nightcat3254/venera-sources | 1.0.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | cf5b00660e9eede879563d17a0196a657078ff862da74bfb3b8c87c35dbd228d |
| 漫画柜 | ManHuaGui | 1.2.2 | nightcat3254/venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.2.2 未严格高于清单现有版本 1.2.3 | 725638d97abbabd8a0c5906a13ed473a19d7d0273f4493104896c336b6221b70 |
| 爱看漫 | ikmmh | 1.0.7 | nightcat3254/venera-sources | 1.0.0 | 试跑但不收录 | 同 key 有更高版本的候选 3.0.2 | bccc5c4ab0915d09f71e214ec9362e4534aa5ac8ae5a3a677d15f940c4002e6b |
| 优酷漫画 | ykmh | 1.0.1 | nightcat3254/venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.7 | cf27c3a5fa154a3efee72f1f7508b17a36e186957f402d225042be9aa4482ad6 |
| GoDa漫画 | goda | 1.2.2 | nightcat3254/venera-sources | 1.4.0 | 试跑但不收录 | 同 key 有更高版本的候选 1.2.4 | 0fcf105c1d360a97c0ff0221788761fa75c7c09a2c22d78e09f52ce330a44462 |
| 漫画人 | manhuaren | 1.0.1 | nightcat3254/venera-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.1 | 271bac42cecf82bb672ed5077f204775739b962dde3858f216f5b66f4c8e25ed |
| jcomic.net | jcomic | 1.0.1 | nightcat3254/venera-sources | 1.4.6 | 自动收录 | 1.0.0 → 1.0.1，未新增主机名 | bd644a10c65b11f959ace0ff4d306bfef05c91d3488758d04ac9dbb1a23d847d |
| CCC追漫台 | ccc | 1.0.2 | nightcat3254/venera-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.2 未严格高于清单现有版本 1.0.2 | 341c449b85fcd62ab1f4bdaf64d9b36e9da651ad0df89882a7a8590dc15dbfe7 |
| 热辣漫画 | hot_manga | 1.0.1 | nightcat3254/venera-sources | 1.6.0 | 试跑但不收录 | 本仓库自建维护的源，不自动替换 | 59b5ae525fca08093a16f5f0496c5c681763ae6fc0e92dbb2bd9bbaf350083d9 |
| hitomi.la | hitomi | 1.1.3 | nightcat3254/venera-sources | 1.4.6 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | b323cb07bae1c702a33aff4d2e9082161b5665b4112b39e0cbe312d5a9c369ef |
| 漫蛙漫画 | manwa_routes | 2.3.3 | Ra1nbo-w/mhy-v | 1.16.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 8b7a65e5a520003d9ce6885848f882ab6b9f50a286bb50109835a5cb5303d5ba |
| 如漫画 | rumanhua_com | 2.1.2 | Ra1nbo-w/mhy-v | 1.16.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 3a383515749605a38609e8b5260e1f9aaf6aefd4f2dde22a38c07d9e606b93f2 |
| Komiic漫画 | komiic_cc | 2.3.3 | Ra1nbo-w/mhy-v | 1.16.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 0d627b63113b1e0ca2c4180df732fd15f9b50f919919e8efaf7159ba99355514 |
| 漫画屋 | mhua5 | 2.3.3 | Ra1nbo-w/mhy-v | 1.16.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、deletecookies、getcookies、loginwithcookies、loginwithwebview、setcookies | 63b165b1065239b07d94c3a83750824fde8a53bc1c2afc9b0af5f0bfd0195b6c |
| 瓜子漫画 | guazimanhua | 1.0.1 | Ra1nbo-w/mhy-v | 1.16.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 4f94b6801f09db7534de9f98c650e686ff6ff7dfbf5658a81a1b6d38b2ff2d1b |
| MYCOMIC | mycomic | 2.3.3 | Ra1nbo-w/mhy-v | 1.16.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 763e7973a8ae82fe2af031bcf24b51796435dd840d45791b87ae2798e38ef826 |
| 包子漫画 | baozi | 2.3.3 | Ra1nbo-w/mhy-v | 1.18.0 | 试跑但不收录 | 新增凭据能力：getcookies、loginhost、loginwithcookies、loginwithwebview | 445daa4d7caace438f7e1a1f9477b8e39fffb8f87b70c969a78aa63930410114 |
| 漫自由 | mheee_catalog | 2.3.4 | Ra1nbo-w/mhy-v | 1.16.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、deletecookies、login、loginwithwebview、password | ff7d63b45ec92bfd7e78565bfa29becff2c94da2a040d6e18cab9ae235b62dc9 |
| 漫蛙漫画 | manwa_me | 1.0.2 | shixuit/venera-next-manwa-me-source | 1.4.6 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、deletecookies、loginwithcookies、loginwithwebview、setcookies | e6435ddc4ab45c3470150078a5240236bccb8f02d9647549d8f0a4cf36e666cb |
| 一耽女孩 | yidan | 1.0.0 | sy0sy0/V | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 6d2fac84aa85f39c9a05d9846745f9dde22074d98fa2121635720c72248f0d80 |
| 漫画人 | manhuaren | 1.0.1 | Taototo/venera-comic-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.0.1 | 2fbb6236652b0ea8776cd46d1b44e4ffc57d7812576550ddfe824ec8688ec42d |
| 禁漫天堂（18+） | jm | 1.4.1 | Taototo/venera-comic-sources | 1.5.0 | 试跑但不收录 | 版本 1.4.1 未严格高于清单现有版本 1.9.3 | 4d0b8897c919c41ef2d44a55c9960ba931c46cc936fc808858e8dccf818cb39b |
| 包子漫画 | hj_baozi | 1.2.5 | Taototo/venera-comic-sources | 1.0.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com | 938dc1e12538f3200a1ce5852384dc2da5c8d45fec8c1b43ce3b70698cb8e564 |
| 好看漫画 | private_haokantxt | 1.0.0 | Taototo/venera-comic-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 95f12c032580b53e0f7f950f3574a586b1229b0f0b32cf214f286421f04c08d6 |
| 瓜子漫画 | private_guazimanhua | 1.0.0 | Taototo/venera-comic-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 1ee6cd9ca0b9508da4e0b008e93ecf959c5475c8a5ccae371f86c4a2f54d44ad |
| 魅影画廊 | private_myhl | 1.0.2 | Taototo/venera-comic-sources | 1.2.0 | 自动收录 | 1.0.1 → 1.0.2，未新增主机名 | 898fd65f78c53deaa6f7850b58ec499d76c4d55a7c9024208e35263c134b4eea |
| 韩漫屋（18+） | private_hmanwu | 1.1.2 | Taototo/venera-comic-sources | 1.0.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、authorization、login、password | 9d0be11ce76a7027a8a1e990b2159dc9d534acfb98778e05d447555ed9288d48 |
| SZZS / 4KHD | photo_deck_4khd | 0.1.7 | tide23333-max/venera-photo-sources | 1.17.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | b08cf69155f15816b8264c49c27daf4a0a28bac485178e61d67eb92c89e3ce7c |
| GirlStop | photo_deck_girlstop | 0.1.4 | tide23333-max/venera-photo-sources | 1.17.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、deletecookies、getcookies、login、loginwithwebview | f8ebab172959a71ed447c310767c8623f1cc726a9ba0166881a4ef6f870064c5 |
| DANRYOKU | photo_deck_danryoku | 0.1.6 | tide23333-max/venera-photo-sources | 1.17.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 8224c5f2de04a6381218dfb7a735456b3b453acecffe988c201509a8515a2578 |
| Everia Club | photo_deck_everia_club | 0.2.4 | tide23333-max/venera-photo-sources | 1.17.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、cookie、deletecookies、getcookies、login、loginwithwebview | 1cf4d225ad85622faac0ac3fe97707215d17383ab22b008ed60bbc17ff369de5 |
| V2PH | photo_deck_v2ph | 0.3.48 | tide23333-max/venera-photo-sources | 1.17.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 685ae6bde5a5d79d902badcf2e5db42e72adcd2222a56fb112765ab68179b607 |
| 极速漫画 | jisu_1kkk | 1.0.0 | token1008/venera-cn-64bit | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 2a2874b992ab5d632c5e68bbac2b044f022ebe05649c7be5a8d5580af4bc7e79 |
| 看漫画 | kanman | 1.0.0 | token1008/venera-cn-64bit | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 2.2.7 | 34eec9fe833cc3184b0737a37b0fe3865c539d8c231fc76ccb55f29e3eefe9f1 |
| 动漫啦 | dongmanla | 1.0.1 | token1008/venera-cn-64bit | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 62b7d99ee12997f0e3f4e244f626d95e83d2a3060b8ad4eb1212a37213378800 |
| 漫客栈 | mkzhan | 1.0.0 | token1008/venera-cn-64bit | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.4 | c57fecd89d364edab67b412a5c864f0599570775d8eb1e4eb7a3de0889302f26 |
| 腾讯漫画 | acqq | 1.0.0 | token1008/venera-cn-64bit | 1.0.0 | 试跑但不收录 | 新 key 涉及凭据能力：cookie | 6c155c4db1d0ebb1d51c626a7f201048dddd02b81f0315b33b2982305b0c73e2 |
| 诊断与日志上传 | venera_diag | 2.1.2 | token1008/venera-cn-64bit | 1.0.0 | 试跑但不收录 | 新 key 涉及凭据能力：authorization、cookie | 6435b641481be521f8bb7c8195f53955bba7cc86122cd7ee325059c31ca0eb3d |
| カドコミ | comic_walker | 1.0.2 | token1008/venera-cn-64bit | 1.6.0 | 试跑但不收录 | 同 key 有更高版本的候选 1.1.0 | acbf044b6ef6131037fd518874d2de5b7d66891db1e8ec5ac9837901f0d7d561 |
| GoDa漫画 | goda | 1.2.3 | token1008/venera-cn-64bit | 1.4.0 | 试跑但不收录 | 同 key 有更高版本的候选 1.2.4 | 5e4bfcb321979017ea4a6b59aaf44e67a45f32417f14c690f2102e65cba1439f |
| 少年ジャンプ＋ | shonen_jump_plus | 1.1.2 | token1008/venera-cn-64bit | 1.2.1 | 试跑但不收录 | 版本 1.1.2 未严格高于清单现有版本 1.2.0 | ddd6421d3095f04d22a3cf82256a52bf68792b8241b8513d912c4718fd6b42c4 |
| Komiic | Komiic | 1.0.5 | VComic-org/venera-comic-source | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 2d2e4aa8068355d265e57d3c4a15ecf1bc9def27ff38cc73b47d0d837658f5ec |
| 爱看漫 | ikmmh | 1.0.8 | VComic-org/venera-comic-source | 1.0.0 | 试跑但不收录 | 新增主机名：raw.githubusercontent.com、ymcdnyfqdapp.ikmmh.com | 23ca88878d53f69b783171e968547f6d9fd62521802d1c599721d9dcbae0ce96 |
| 漫蛙吧 | manwaba | 1.0.3 | VComic-org/venera-comic-source | 1.4.0 | 试跑但不收录 | 版本 1.0.3 未严格高于清单现有版本 1.1.3 | 4f44efdf0626623305e02a8fde4af4cedda906795f26ce3cc3c139c756a0c001 |
| Lanraragi | lanraragi | 1.2.0 | VComic-org/venera-comic-source | 1.4.0 | 试跑但不收录 | 版本 1.2.0 未严格高于清单现有版本 1.2.1 | 3db60747709d72eff454d96bef13e907397ebd2a7e4e9cebd3279bddc5d768cd |
| 栗子漫画 | lizimh | 2.33.37 | Walter498/Walter | 1.2.2 | 试跑但不收录 | 新增凭据能力：loginofficialaccount、logintoken、password | 4782003a73733c27112709bcdef119de01095ac2cb2ce4b6114228487cd3273a |
| 百年漫画 | bainianmh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 84501b357e70a8ad932a377a6c6b518a88f93f5535767012effff3d85c5e47eb |
| MangaDex | mangadex | 1.2.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 4f87da9d6d42f8e39d09985bd7aef824f1e7593f329a61c45ceec6dcbd9c98ef |
| 动漫屋 | dm5 | 1.0.1 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 7.0.3 | 78a751955d9ec6c640585220252757ffbc854331657ac0e7bd04d758dbf6d835 |
| 好多漫画 | haoduoman | 1.0.1 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 66a40a20e5c77e71dfd3a1e3a2214cacee2f7e0fd549e6e3e0e14e61cfed5c14 |
| 看漫画 | kanman | 1.0.1 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 2.2.7 | 2bbc3b44b3fca765b8e4e984158a734aa5ad3811456e19cb9981e02a3ca1db74 |
| Komiic | komiic | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | e9ed391dc6aae13299d368ca2edfa148aac161eb525502078ca11a17d0abe742 |
| YY漫画 | yymanhua | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 3a0dded6b83d8e89281ffa73be5d038abb71163a1c25a5511f23f8ed173b07b6 |
| 桂露莉漫画 | guiluoli | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 50698ca2fc0ffdacdc0a52d8b8088176b9c2e86003268b4d23dda8addce1ca2d |
| 读漫屋 | dumanwu | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 146504b647d58270cf9d01138a948b4093ce9c2f368f7c7ec41625ab6d8d8482 |
| Mangabz | mangabz | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 48cd14f63950f02d57d415dc65f038a22249a62944acd807fc45ac7e1789f62f |
| 漫画160 | mh160 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 8bda9f240300d3eaa59c556833d2a709782c34ec36abe428271cfed7ee1ddf22 |
| 36漫画 | mh36 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 7cac94ea3c1148568d00bbb69e8d34498b44733472f56d9e3e5f7ab4585b0d82 |
| X漫画 | xmanhua | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.8.1 | 5d48f377b60a57c0fd076ad7a4b914946df474c44e658529a69a2c209051ec04 |
| Colamanga | colamanga | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 24f0e6ce8b61d9c048c541f313b0c1ff11fefe850b039ba1b71d2259f175b410 |
| 天天看漫画 | ttkmh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | f89629ba35c9b76c8c85a7b746f6d761c20b86b5fb620cb1bcc8fda36134d7f7 |
| 大树漫画 | dashumanhua | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 151c2241e36e589666c35cf866d86918023bf69cf8e7d54178845b8211e30628 |
| 漫画鱼 | manhuayu | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 42df5b650c70a13e630fb1c773df6aae7824a73653993520c2a07ade1afb647a |
| 入漫画 | rumanhua | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 4a946f6ca208e1aa7ad3156110c96eb9b4cef9c4c5d756b7ed9b142aad957d3c |
| 扑飞漫画 | pufeimh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 2e9cc2c30d2819c99a43b2a43585875c21c84974ba34a03dc3e3035bed0f50b1 |
| 百年漫画 | bainianmh2 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 45c98e71b33e9d348861ed20e9e5e0854fb7dc93f334442ce798aabdaf3b0b05 |
| 好多漫画 | haoduoman2 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | d630b4dd243e06627d4740038e128c474f7bae1b78ec70eeb681e24f1eda4699 |
| 嗨皮漫画 | happy2 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 16b1ebeb1e1f37369367c35a7c24ece64394b5ff4487a7b5d2f52f6829bb0c26 |
| 包子漫画 | baozi2 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | ed55379be8cf13d337b9845fa17bc5f94ec83293da2cb0c83808465b93002be1 |
| 漫画柜繁体 | manhuaguitw | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 57d93bcd74a5f09163df63621f88b57a323b50fccaacbad707955af8d385dd59 |
| 咪咕动漫 | migudm | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | b1fe28747575daa75b32248ff3824c6be4e6b5158b506939b2de5851ea8a61d3 |
| 动漫之家 | dmzj | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | df4e428166a6d9f0cff65f06f0f83f042dd7b2aec0dff3f60569e1d99db15319 |
| 古风漫画 | gufengmh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 08ac104b5091cfd0575948b4573f6f9045153ead15998494497f415c759cce1e |
| 有妖气 | u17 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 7570d2e4453554b90ae924efafde6318106ad33af384db3ec34b9fd73cc63bfd |
| MangaDex | mangadex2 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 811e12f5038e4b6f3ae8460a3d501330273e8901e97e25dae1167ebf398cc44e |
| Komiic | komiic2 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | c515ae96effb945057fc0d982fa39a1a5cc359bd0259eae1c295124c6cde1725 |
| ACG456 | acg456 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 0c20df919a92edfc6962d1d330bc9df2dde116ee3b2277989e83be71065ffa19 |
| ACGN漫画 | acgncc | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 181a418c6769ef0523965ba25fdf4988cfb24c2a843fccb6b0863f9c3617dc1a |
| 哔哩哔哩漫画 | bilimanga | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.7 | 4ee69cd45c7290ceb5b79a747d58830e0c2f180da28dbeb1f9b81ee975b4a9e2 |
| 布卡漫画 | bukamh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.2.9 | 8ab724cea08d98544fba5df04a50f3ab948a02cb6bc3394fbf322e9a7a5f1c43 |
| CartoonMad | cartoonmad | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | e2a3cf6dfd68762d8671b380322e62cf46f2a4bf6c423ea3be4a25140ad1f1df |
| 吹雪漫画 | chuixuemh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 41407917d3b91bba3b4b75237ebddc4fbe7ee07130f3525ff701a4fae8eeb97e |
| 吹妖漫画 | chuiyao | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 97b9e8b17accbc744cd6b41c4b828199339d1c2f0d344cd269de314940f6b6e3 |
| 大树漫画备用 | dashumanhua2 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 6c5dae8a5be602d853fd23aa3ede2f16fc4a2ed09205f6551e1debee62dfc575 |
| 丁漫画 | dingmanhua | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.5 | e7d3e3247c676edb741d8dbb25f68e5cf41e194b316e172eb16a61a50230fb5e |
| Dogemanga | dogemanga | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 同 key 有更高版本的候选 1.0.6 | 6413be028aea9e9730f59915a9751799da0f5f68a67f8b4c6e5273bf06db9863 |
| 读漫屋 | dumanwuorg | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 0d27326532341a1fdf1e4d2ffb6f4353062956405455ec7178b3ee56ede8dead |
| 飞雪漫画 | feixuemh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 54abe9573b6dbe04fcbc614ec678048a3885ec5b3e48ddda8219b9e1f0e8c797 |
| FMH漫画 | fmh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 6f2cc0230466a1f2abe28359f97a38f24330485a65f017c15d7061179a38e0d4 |
| GamerSky | gamersky | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.0 | 4603882d813be826486025455d18bfefd6af86e92e622c3a7d0e5f59c296b26d |
| 国漫网 | guomanwang | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 同 key 有更高版本的候选 2.2.0 | b16cd6785ab8d1c902586244b87292a472e711273b04ad8084e6e6aa6aff30d8 |
| 韩话吧 | hanhuaba | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 6188ccaa384672d6bf09bdc25fa9727e58b5c5c7a5c6eefcf175675eb6ac283f |
| HHXXEE | hhxxee | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 58a18f3e65e6b93d755f7c6ffb661e8d27d61771d5b91253a7e010f4b53b19d4 |
| 热辣漫画备用 | hotmanga | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | eb25ef1b967173041719bf2903c788d7126b59b93db3aec2c249c675e5e34265 |
| 爱看漫 | ikanman | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | f9cefbcbd1ca8f72665ee2ce94847a667e7096adca838987c6ca93e0a17bcd0f |
| 爱看漫繁体 | ikanmantw | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 2c0002a502ec47362990bf2741e35fd7f033bfeb9e0ebae12a7381b855c2a803 |
| 极速漫画 | jisumh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 27869910b1c6c5032f15f9f00f918f01fcb567151c9c612751f6edef0bb2be30 |
| JPM1234 | jpm1234 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | d75b54adc4c05f35e72b20bfdabf82b1f655107b9fb50b97d8658d761bd01b7b |
| KL漫画 | klmanga | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | e32f22a5c6a1edbd2b4d554f59821c09e31729a279238d49640344ddcb31c6a6 |
| MangaRead | mangaread | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | de204d1115a59d674d9a419831817edf5d53d4b512d322380228c250939b2b54 |
| 漫画DB | manhuadb | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 66e5777e2911bb901dad775297a28720cec432be59b5d03d3a409901951bd8e0 |
| 漫画台 | manhuatai | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 51c51f302841a1c46c637538f507d9dbf52276caca943f04b41eecafc96181d1 |
| 360漫画 | mh360 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 082b7b5f3d94fc81b0d8b2b154febd7558f591f9a23476b4d0635f5d126f9fd1 |
| MH57 | mh57 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | eaa72a09562f0c3767661640d0831e351305d6215cef0139243ef242d7f2098b |
| 522漫画 | mh522 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | b20307fccb8fa8717deb9ee25a09fdebdb4c20c3264d56406b4ed933992d7388 |
| 92漫画 | mh92 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 1efdff54fd28185f03bd11697370e16a2535b20c32fe61c2c707b3e1aaeb2214 |
| 快看漫画 | mkzhan | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.4 | ef3180b57ffb6c32aaceede332b3a5f5e4812e7153aaceb4b174eb85889a6099 |
| MKZHANW | mkzhanw | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | ce0e736de76c38bddba3b03d80aa1fd9f9f674f75509bfb754287c851eb7bd89 |
| 梦游漫画 | mumumh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | c9ee59de31161808432ad3672882c508e75b310bfe4ab8b04da682f15cee4942 |
| MX趣 | mxqf | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 53a3adca770d099642d4da4c80c3c18e9854807e367bb12bc233216a711bea49 |
| 奇漫画 | qimanwu | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 0951a76595bf01f6c99d62ab8b49460ef38c4e393552fa8ac514c6d752be3e22 |
| 奇妙漫画 | qimiaomh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 551bab2142703d5c3201ae6095eb138296c16aa1940d586fc4a6e829725a9cd0 |
| Rou韩漫 | roumh | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 03e823e4286c0e3886c0a0558099d9f8c24d07f0df4df665e6a22b1d198fcfc2 |
| SF轻小说 | sfacg | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | b4ab2f8472a99eb4357c6dd3fb861e44265c8be3be4ae452dfd626fe08bad158 |
| 西西漫画 | sisimanhua | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 86279ebe75df2d56f9990b4b3d9f6c7c0e0ff2ce27c0e493b5bae447337fac49 |
| 搜动漫 | soudongman | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | b224d65ccfa0f3f973b30ef0a7f0fa9e0cba160a4f2dea0851754c9cc881e093 |
| 仙漫网 | xianman123 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 6e54b96e4d5bc3b950a4e2c446b8a32915c8b6015710d211e540dfe5b2d2ff99 |
| X漫画备用 | xmanhua2 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | d3f038f90d82b04ab70b5110b3499eb437f300c1863ed781dd2b6706df78fd2b |
| 一本漫画 | yibenmanhua | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | f0cfd7e0bb1a5e78ea854e770ec3548f01c1cfd9de846ff56b45a60578ad7c32 |
| 优动漫 | youdm | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | b152e216e84d22e76fc3a043d0f2b75f70ac6e70d4a2daaf063989dbd7a5dae6 |
| YY漫画备用 | yymanhua2 | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | ef36d29508d9268539bc00e3259581272fd4cc2fdca8cc951fd1e22756e2b5ab |
| 知音漫客 | zymk | 1.0.0 | weihanlong267-spec/Venera-Next-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 46ab685a91fab10dc9f3e8b6ee5e6b3166067e43ef4585f5f047dd1165e6e2ac |
| 极速漫画 | legacy_1kkk | 0.1.0 | wuliaoe/venera-extra-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | eb0e0aa7c715ce71a3a932b20aa4c8bbcc8a29d7136746a9d766a95b010e91ae |
| 51漫画 | legacy_51sami | 0.1.0 | wuliaoe/venera-extra-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | c4b40776f977d229eee6ed5eaa7fcb000cd361bce2d5f0591037774ecaee6f52 |
| 大魔兔 | legacy_damotu | 0.1.0 | wuliaoe/venera-extra-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | cff311745f5b1ad664e4b19dba062cf3e974cd3ec988d4841cd13b14e06a617f |
| 看漫画 | legacy_kanman | 0.1.0 | wuliaoe/venera-extra-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 8ab8a3e0ccfe10462264f0130820c579dcd3bdcf3adfdf7100c255522585c19f |
| 神漫画 | legacy_taomanhua | 0.1.0 | wuliaoe/venera-extra-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 58e772b980531ede08561213022dfcb4163b9ce131d5431e6662ad5af1e9982d |
| 733漫画 | legacy_733so | 0.1.0 | wuliaoe/venera-extra-sources | 1.6.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | c502bad23746384baf352bee7a4425a92b5d2293d0de6d464989c02040cdd823 |
| 漫画联合国 | legacy_comicun | 0.1.0 | wuliaoe/venera-extra-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 3e601fef4cf97bc2ef723af643564b019e0c7b146ccd73ed0d853547f474dbe2 |
| 六漫画 | legacy_hbdsfj | 0.1.0 | wuliaoe/venera-extra-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 3a045fc9d3dea78ad196fb3317b5a7b73fd8c14b6a5982d4134fc52e0999288d |
| 漫蛙 | manwa | 1.0.0 | xiaoxingmian/venera-configs | 1.4.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.6 | f40d0f77dedeb8a0a4c38dbb59d18686cb7b422bc41aae5bdc79ac88f0d20b81 |
| hitomi.la | hitomi | 2.0.0 | xiaoxingmian/venera-configs | 1.4.6 | 试跑但不收录 | 新增主机名：ltn.gold-usergeneratedcontent.net、tn.gold-usergeneratedcontent.net | 8b5bc5f7dbd3c9e20f944fb328bc2a6256ceee0a234cf2fda11f4631611332c2 |
| 拷贝漫画 | copy_manga | 1.6.1 | xiaoxingmian/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | e0a8d25704b83e3efcf757c0f6b80449bb2404bab5852ec5948a8ded44a99eea |
| 爱看漫 | ikmmh | 1.0.8 | yelongyue197-svg/venera-sources | 1.0.0 | 试跑但不收录 | 同 key 有更高版本的候选 3.0.2 | c18c32e12b3ffa9e489c0d9792ee828b9df16ff8948b15eee8b718503871ec91 |
| Komga | komga | 1.0.1 | yelongyue197-svg/venera-sources | 1.4.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 7d11fbc62c254a8f2909fc3bdac3762f704b83e03de046fe3d9e209632a73768 |
| Komiic | Komiic | 1.0.6 | yelongyue197-svg/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 31f0b78a6bf090743763f072e4d5b1a2e20666813ea5b1ef40b079b5f3519f09 |
| nhentai | nhentai | 1.2.1 | yelongyue197-svg/venera-sources | 1.0.0 | 试跑但不收录 | 新增主机名：i4.nhentai.net | 40d2742d0f7bff46abda291d5a564c221bcc8ac0ff019cdc83bf833fdc4f52b0 |
| 少年ジャンプ＋ | shonen_jump_plus | 1.1.3 | yelongyue197-svg/venera-sources | 1.2.1 | 试跑但不收录 | 版本 1.1.3 未严格高于清单现有版本 1.2.0 | 3b1f2c677db6e6ae8217e32af8d191bc3352bd23e58f9965cee21daa9521344b |
| 漫本 | manben | 1.0.0 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.0 | 53b79cb16a07e05e1910f77c03a55ef62e4417b4ca94e9b757fcfdce82475dc3 |
| 动漫屋 | dm5 | 1.0.0 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 7.0.3 | e948c055697747d401ba2177e95d4c341cbd22d894411e85661011a7fd527543 |
| X漫画 | xmanhua | 1.0.0 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.8.1 | 89fb57efa92d994006310f45e8aec0a4ea6253bb273a0d58b612d568a2b0e1b2 |
| 漫画看 | mhkan | 1.0.0 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.7 | b7cae7695bd43aa034ce3a050e686550d7ae50c4fe359a5ac4ab354430714849 |
| 漫画皮 | manhuapi | 1.0.0 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.4.2 | 9ca6d84bf82e3ca03415cd0e05739767d11d32476527833d3048f54b876076c5 |
| 包子漫画 | baozi | 1.1.7 | YHQY-Dev/venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.1.7 未严格高于清单现有版本 1.1.7 | 1d16542756f3bbaa4f699fbf55996239c3842a3c188b05e72b8045c6fd95d650 |
| 如漫画 | rumanhua | 1.1.0 | YHQY-Dev/venera-sources | 1.4.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 066120d2cf429efa904c7dc241e793e0ea16108e4bfc6ff482eadf50f7e45c3b |
| Hachiraw | hachiraw | 1.1.1 | YUIRIKIiii/venera-sources | 1.6.0 | 自动收录 | 1.0.0 → 1.1.1，未新增主机名 | 5fa4f3b3734d18239695bf83600b5ae230987bbf6e62fc3af84b611003569534 |
| 包子漫画 | bzmgcn | 1.1.1 | YUIRIKIiii/venera-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | bdecb2aa93b51026f257c8ea3595e18b84ce027bbc1f47ee62d9e65b20c0dd67 |
| 拷貝漫畫 | mangacopy | 1.1.1 | YUIRIKIiii/venera-sources | 1.6.0 | 试跑但不收录 | 新 key 涉及凭据能力：account、authorization、cookie、loginwithcookies | 6aa12f16583dae640200e5e95268646f26be592e82bc7a83219d9423bf3fcad1 |
| 拷贝漫画 | copy_manga | 1.4.8 | yuxuanmian/venera-configs | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | f4260141dea3563a248c76d474afa8ad49e7c95f24c736dd73019e0f423a822a |
| Picacg | picacg | 1.0.13 | yuxuanmian/venera-configs | 2.0.0 | 试跑但不收录 | 新增凭据能力：cookie | 4cc75abd2b8ec5eb2cbf458260b538639483713fbfdd45514646509d6f3aeb82 |
| nhentai | nhentai | 1.1.1 | yuxuanmian/venera-configs | 1.0.0 | 试跑但不收录 | 版本 1.1.1 未严格高于清单现有版本 1.1.1 | 235954360ecdc2bab69dae7639374afaa62bd6a7842a59d0136304e9bcf3094c |
| ehentai | ehentai | 1.2.1 | yuxuanmian/venera-configs | 1.5.3 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 977de44db25ee29ce6b80ccec1cccc16b69f3ef846d95a34f8b6c73584241550 |
| 禁漫天堂 | jm | 1.4.3 | yuxuanmian/venera-configs | 1.5.0 | 试跑但不收录 | 版本 1.4.3 未严格高于清单现有版本 1.9.3 | 2927df4f3eae6aed3e19d319a5821feac581793c1fa6609c79d21d98c6c03f43 |
| 漫蛙 | manwa | 1.0.18 | yuxuanmian/venera-configs | 1.6.0 | 试跑但不收录 | 版本 1.0.18 未严格高于清单现有版本 1.1.6 | f120157be86ec5f34ff5ed2fbfdb068ad50d432ce289ca67ceeeaa876ef574c5 |
| X漫画 | xmanhua | 1.0.0 | yuyuyu529/venera | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.8.1 | ef06cd614412f0d15a594b493c4ebea14091df870d01c1b250aa15affe708187 |
| 卡拉漫画 | kalamanhua | 1.1.0 | yuyuyu529/venera | 1.0.0 | 试跑但不收录 | 新 key 涉及凭据能力：cookie | 40974a240f6993a6e2cfc394dccbdbd61c64dfe54c6ca388443ce73003a48041 |
| K-Mansin (韩漫) | kmansin09 | 1.0.2 | yuyuyu529/venera | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 02a0d90b34f17d08d873f8abbced467c18b9c071954864f6171ff2a3fd94e4e9 |
| KLManga(生肉) | klmanga | 1.0.0 | yuyuyu529/venera | 1.0.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | c1f129e654e9031bc8582f7d65feeeb2d91b693a37e0835d77adcb4995baa514 |
| Rawkuma 生肉 | rawkuma | 1.0.0 | yuyuyu529/venera | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.0 | fc9ac7ed1efab09cc477195a302f1316ea2b2e47b9dd036ffc84a2b8fd9c7774 |
| Dokiraw | dokiraw | 1.0.2 | yuyuyu529/venera | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | fb861b4f57f3bf64466c090fb9e12677000945c0f063d352ed6fffb2850329ab |
| Klto9 | klto9 | 1.0.3 | yuyuyu529/venera | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | dacecb6bf46a5a236c1f8617aa4c81369ae646d33c58d5e31c6374f0cdb6f02f |
| Manga1000 | manga1000 | 1.1.0 | yuyuyu529/venera | 1.0.0 | 自动收录 | 登记仓库的新 key，使用匿名样本 | 2b843f03f678177daf3427836b293526cf2c3e7b4077918616928b1a9444b702 |
| マガポケ Magazine Pocket | magazinepocket | 1.0.1 | yuyuyu529/venera | 1.0.5 | 自动收录 | 登记仓库的新 key，使用匿名样本 | dea854e67e2ad373a5cd21727e064a415f5b3a38bf15b9db83559df579532476 |
| Mangabz | mangabz | 1.0.0 | zakkida/venera-sources | 1.6.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 8ec53577ba8e5a865589884f3d2be53ec108aff1085610124e66444e943c91b3 |
| 拷贝漫画 | copy_manga | 1.4.4 | zakkida/venera-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | fcb90412e0d16323340337e815267bb02c6ca0491c00cbfabe55241ed67029ac |
| 拷贝漫画M | copy_manga | 1.4.4 | zakkida/venera-sources | 1.6.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | e2ba75d47461ea726af9fdd933e779ce8ec1bb24cd40ddca033650d6026b99a2 |
| Komiic | Komiic | 1.1.0 | zakkida/venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | c01d8348577ca1fa83264d29071af81eca2346aaa026da42ab55c6dce0c32955 |
| hitomi.la | hitomi | 1.1.3 | zakkida/venera-sources | 1.4.6 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 7aeef0e996adbf5a8ee49bd8079f8c9d1fedbde3b9205782647212734f94f7a1 |
| 优酷漫画 | ykmh | 1.0.2 | zakkida/venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.0.2 未严格高于清单现有版本 1.0.7 | f862f6aaac364564740ea77672fa248811d94c9176a6b1c73a42387bc9430ffe |
| 漫画1234 | mh1234 | 1.0.1 | zakkida/venera-sources | 1.4.0 | 试跑但不收录 | 新增主机名：gmh1234.com | 913f1b26d976ddf2d67bbd6f56585453120fa9af90e9aa4b3bea50d1fa746538 |
| Komga | komga | 1.0.1 | zakkida/venera-sources | 1.4.0 | 试跑但不收录 | 同 key 同版本有多个不同构建，需人工选择 | 550a18cf941e8f63904b0248ebc39329d124f8b8e259f7cc925873d89930bb79 |
| 漫客栈 | mkzhan | 1.0.1 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.1 未严格高于清单现有版本 1.1.4 | 1959122cc804977ad90f8b09f23379af3e20fd23cd2ef4dab5da21ad8a854b67 |
| 动漫啦 | dongmanla | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | d447e6094f06b4c15c53ec18b04cfc8d19a02a2f268235287dd77c2a0609ec74 |
| 漫画柜 | manhuagui | 1.2.2 | Zicheng0326/my-venera-sources | 1.4.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | a70d41ae9b2a8c12430a97c52e154a811bb272e36ff905594929a86c786d56e8 |
| Mangabz | mangabz | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | bac41b0b008db6e18d52bb6975ffcb54a10b63526243075d53bf369a12c7fdc2 |
| 漫本 | manben | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.0 | 857078783fc13901bba12ccdbe9e61c6d2e344bfbcd8fc044d207d2e9c7d7f55 |
| 动漫屋 | dm5 | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 7.0.3 | 23d16ca1bd1848acd3177fd8f1040406a90302e502bf1483c3221e1afb3171d1 |
| X漫画 | xmanhua | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.8.1 | cd69b8e353ab985a755aacbd818499f7188d0031b4d16665129eb02d78c41bde |
| 思思漫画 | sisimanhua | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 24bc9bc9f6836790010f2610874765bf0d1978302015523570358cf1dfabb719 |
| 漫画看 | mhkan | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.1.7 | c4e413124508117a54fb268af125e744eeece603a974f045f07c46d174524140 |
| 热门漫画 | remenmanhua | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 6618d81a425fb79ee67bee788f97317cc87e738caa0233ca9c1a9874ac9bf9a3 |
| 漫画皮 | manhuapi | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.4.2 | 6261205a904317e0f966613930a21aaa679384f2246d1b102cddab820e8b001e |
| 爱飒漫画 | isamanhua | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.0 | 1819bb5a5a4be11ba95e4429e09aa5d303286097221a5f0bb6ce485beb4e5af1 |
| 看漫画 | kanman | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 2.2.7 | fd979921b04b0c0aefc8927f4dfe6af0575348db542f0110aa1a560a9f6c0e91 |
| 包子漫画 | baozi | 1.1.7 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.1.7 未严格高于清单现有版本 1.1.7 | 7d5b1645ae5cab77d662f718b559b816321ded7fcb31062f85c9620b49fba75d |
| 漫蛙 | manwa | 1.1.6 | Zicheng0326/my-venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.1.6 未严格高于清单现有版本 1.1.6 | f1deb62e8300f28934498e426857439a3708f10c1bfa68e881233df869428f2f |
| 如漫画 | rumanhua | 1.1.0 | Zicheng0326/my-venera-sources | 1.4.0 | 试跑但不收录 | 与清单现有源重名或属于已合并的 key | 0e2041ca3177a48c2bcde2fc54929c26afa5f0b773ec0cdee7e81ab9c270a784 |
| 布卡漫画 | bukamh | 1.0.0 | Zicheng0326/my-venera-sources | 1.4.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.2.9 | f5c8c65ab34ddf7fc9bdeab95ad054666f0b1e0e0a1719bab4b6ceb063aad023 |
| 次元漫画 | cycomic | 1.0.0 | Zicheng0326/my-venera-sources | 1.0.0 | 试跑但不收录 | 版本 1.0.0 未严格高于清单现有版本 1.0.3 | 089712e928638293a05efbbed52da9ece5367baf684a303ccce64d274968550d |

## 未登记仓库的文件（不下载、不执行）

已登记仓库的索引指向了这些未登记仓库。确认可信后在 monitor/upstreams.json 登记，才会进入前两条通道。

- `940440952/comic-sources`：漫画站（key `venera.js`，`venera.js`），来自 `morpuct/venera-sources-hub` 的索引
- `AXmishell/venera-configs`：嬉皮漫画（key `hipmh`，`hipmh.js`），来自 `L-wizxm/venera-extra-sources` 的索引
- `YongkeDet/V-configs`：百合会（key `baihehui`，`baihehui.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：包子漫画（key `baozi`，`baozi.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：香香腐宅（key `boylove`，`boylove.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：CCC追漫台（key `ccc`，`ccc.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：カドコミ（key `comic_walker`，`comic_walker.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：comick（key `comick`，`comick.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：拷贝漫画（key `copy_manga`，`copy_manga.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：拷贝漫画(多账号)（key `copy_manga_multi_accounts`，`copy_manga_multi_accounts.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：ehentai（key `ehentai`，`ehentai.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：GoDa漫画（key `goda`，`goda.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：H-Comic（key `hcomic`，`hcomic.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：hitomi.la（key `hitomi`，`hitomi.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：热辣漫画（key `hot_manga`，`hot_manga.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：爱看漫（key `ikmmh`，`ikmmh.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：jcomic.net（key `jcomic`，`jcomic.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：禁漫天堂（key `jm`，`jm.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：Kavita（key `kavita`，`kavita.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：Komga（key `komga`，`komga.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：Komiic（key `Komiic`，`komiic.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：Lanraragi（key `lanraragi`，`lanraragi.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：MangaDex（key `manga_dex`，`manga_dex.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：漫画柜（key `ManHuaGui`，`manhuagui.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：漫画人（key `manhuaren`，`manhuaren.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：漫蛙（key `manwaba_imagefix`，`manwaba_fixed.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：漫画1234（key `mh1234`，`mh1234.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：18漫画（key `mh18`，`mh18.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：漫小肆（key `mxs`，`mxs.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：MYCOMIC（key `mycomic`，`mycomic.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：nhentai（key `nhentai`，`nhentai.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：Picacg（key `picacg`，`picacg.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：少年ジャンプ＋（key `shonen_jump_plus`，`shonen_jump_plus.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：紳士漫畫（key `wnacg`，`wnacg.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：优酷漫画（key `ykmh`，`ykmh.js`），来自 `YongkeDet/venera-configs` 的索引
- `YongkeDet/V-configs`：再漫画（key `zaimanhua`，`zaimanhua.js`），来自 `YongkeDet/venera-configs` 的索引
- `caitlin-cheng-ccc/venera-configs`：如漫画（key `rumanhua`，`rumanhua.js`），来自 `L-wizxm/venera-extra-sources` 的索引

## 索引获取问题

- `137syh/venera-syh`：漫画源07：HTTP Error 404: Not Found；漫画源08：暂不执行非 GitHub 原始地址；漫画源09：HTTP Error 404: Not Found；漫画源10：HTTP Error 404: Not Found
- `2869893488/ikmmh-venera-source`：HTTP Error 404: Not Found
- `6678670jsy/venera-sources`：HTTP Error 404: Not Found
- `893954529/venera-configs`：HTTP Error 404: Not Found
- `Bandcomic/RESTful-venera-source`：HTTP Error 404: Not Found
- `BlueStarOne/bluestarone.github.io`：HTTP Error 404: Not Found
- `ChenTeea/veneresource`：HTTP Error 404: Not Found
- `cheyou001/venera-sources`：HTTP Error 404: Not Found
- `F22822/22822`：HTTP Error 404: Not Found
- `kuiti/manga-source-index`：HTTP Error 404: Not Found
- `l233333333/venera-sources`：HTTP Error 404: Not Found
- `LuckyLxi/Sources`：HTTP Error 404: Not Found
- `morpuct/venera-sources-hub`：311漫画：HTTP Error 422: Unprocessable Entity；4399漫画网：HTTP Error 422: Unprocessable Entity；51漫画：HTTP Error 422: Unprocessable Entity；51漫画：HTTP Error 422: Unprocessable Entity；A漫：HTTP Error 422: Unprocessable Entity
- `NinEvandesu/venera-configs`：HTTP Error 404: Not Found
- `nukbodu/mh-configs`：Komiic：HTTP Error 404: Not Found；Picacg：HTTP Error 404: Not Found；nhentai：HTTP Error 404: Not Found；紳士漫畫：HTTP Error 404: Not Found；禁漫天堂：HTTP Error 404: Not Found
- `QWWWQ-MIX/venera-sources`：HTTP Error 409: Conflict
- `snowf14k3/venera-komiic-multi`：Komiic 多账号：暂不执行非 GitHub 原始地址
- `Taototo/venera-comic-sources`：再漫画：固定源码路径无效；漫小肆（18+）：固定源码路径无效；拷贝漫画：固定源码路径无效；大人漫画（18+）：固定源码路径无效；开心看漫画（18+）：固定源码路径无效
- `yelongyue197-svg/venera-sources`：动漫啦：暂不执行非 GitHub 原始地址；妙趣漫画：暂不执行非 GitHub 原始地址；六漫画：暂不执行非 GitHub 原始地址；动漫屋：暂不执行非 GitHub 原始地址
- `zetriumyx/noyacg-source-venera`：HTTP Error 404: Not Found

## 新仓库线索

仅列本次 GitHub 更新排序搜索第一页的未登记仓库，尚未认定为漫画源，不代表全网穷尽。

- `laincat/VeneraCat-Sources`：Shared cross-platform source collection and converters for VeneraCat
- `aldobarduconeto/Venera`：Leitor multiplataforma de quadrinhos locais e de fontes online. O aplicativo é desenvolvido com Flutter e oferece suporte a fontes extensíveis escritas em JavaScript.
- `CyrilPeng/Venera-Next`：VeneraNext 是一个跨平台漫画阅读器，支持本地漫画、WebDAV 漫画源、第三方网络漫画源，支持 Android、iOS、Windows、鸿蒙、Linux、macOS 平台。
- `lwtor/venera-native`：Android 原生漫画阅读器，使用 Kotlin 与 Jetpack Compose 构建，兼容 Venera 漫画源生态。
- `huangjun7hb/venera-next-sources`：
- `bangbang23333/venera-web`：自托管漫画阅读器：复用 Venera JS 源与本地漫画目录，Web/PWA 版 Venera（Node + Fastify + React）
- `zh123saa/venera-sources`：
- `venerahome/venerahome.github.io`：Venera Hasanova · Imoti Premier · Property in Greece
- `SayrainhurryVON/venera--source`：
- `Kyosee/VeneraX`：基于 Venera 增强的跨平台漫画阅读器，支持 AI 翻译、鸿蒙系统及更多功能。 ／ An enhanced, cross-platform comic reader based on Venera, featuring AI translation, HarmonyOS support, and more.
- `Venera-Works/Venera-Plus`：VeneraPlus 是一个跨平台漫画阅读器。
- `NagasakiAno/VENERA_NEXT`：强大！可爱！自动化！一往无前！
- `NONO-ChisaKotegawa/venera-sources`：Venera 漫画源订阅 · 15 个中文漫画站
- `Yo1sing/Venera-Edge`：A comic app, but built with FRB (Flutter Rust Bridge).
- `noelle-silva/Venera`：
- `yuxuanmian/venera`：A comic app
- `Suuunyh/venera-direct-sources`：
- `3176289965f-ai/my-venera-sources`：
- `laincat/VeneraCat-Core`：Shared Go core for the Nekularity (iOS) and Nekophage (desktop) clients: Venera-compatible comic sources, video plugins, .venera backups. GPL-3.0
- `laincat/Nekophage`：Nekularity 的桌面端：Venera 兼容源阅读与视频播放（Go + MyGo）
- `vibub/Venera-Source`：
- `HALFFMWY/Venera-duo`：
- `bandcomic/RESTful-venera-source`：
- `amke79/venerastudios-site`：
- `haukuen/venera`：仅自用 ／ For personal use only
- `AKILBEK-UR/venera`：
- `Arteiimis/venera-lean`：Windows 与 Android 上的本地漫画阅读器
- `venera-app/venera-prime`：A comic app,but prime
- `xl1222/VeneraLite`：
- `Venera0207/venera-portfolio`：
- `gallhall/venera-v`：venera-v：支持漫画和视频的开源阅读器，基于 venera，支持 Android、iOS、Windows、macOS、Linux。漫画源列表：github.com/gallhall/venerav-configs · 更新频道：t.me/VeneraV_Updates
- `YearnMoonh/venera-ios`：Venera comic reader optimized for iOS
- `Taototo/ManComic`：A Flutter comic reader app based on Venera
- `333135/venera-comic-sources`：
- `vrs17/Venera-ai`：
- `vonhezhou/mansou`：漫搜：支持多源聚合搜索与下载的自托管漫画工具，兼容 Venera 漫画源插件，适用于 NAS / VPS 部署。
- `Dilnazochka/Venera_vizazh`：
- `Walter498/manwa-source`：漫蛙 (manwa) comic source for Venera
- `wxcdxmn/venera-sources`：Venera comic sources: TOONTOP + MANGA18FX
- `wxcdxmn/toontop`：TOONTOP (toontop.io) Venera 漫画源
- `wxcdxmn/manga18fx`：MANGA18FX (manga18fx.com) comic source for Venera
- `JIEQCH/my-venera-configs`：
- `opaiopaio/Venera-Nas`：Venera 漫画阅读器 - SMB/NAS 定制版，支持访问NAS保存的漫画，支持将漫画下载到NAS存储中
- `w13630039663-bit/venera-miuix`：一款支持漫画阅读器（支持picacg 禁漫 nh ex和其他正常 混合）漫画和图库功能——采用Miuix风格重构的Venera。
- `AXmishell/veneraGo`：veneraGo，基于venera1.6.3开发
- `xswlsbhhh/venera-comic-sources`：Venera 漫画源（由阅读/Legado 书源改写）
- `lc2024924478-del/venera-all-in-one`：
- `Aezir/venera-sources`：VeneraX 漫画源订阅与实测清单
- `AllOut0129/my-venera-sources`：
- `Venera-hub145/grade9`：Present Tenses, Past Tenses, Future Forms, Modal Verbs, Conditionals, Passive Voice, Reported Speech, Relative Clauses, Gerunds & Infinitives, Articles & Determiners.
- `Venera-hub145/file-C-Temp-Rar-EXa12520.43072.rartemp-english-grammar-hub-index.html`：Present Tenses, Past Tenses, Future Forms, Modal Verbs, Conditionals, Passive Voice, Reported Speech, Relative Clauses, Gerunds & Infinitives, Articles & Determiners.
- `jnsingh01/venerabulllife`：Venerabull Life — public website.
- `tanye2333/venera-sources`：个人维护的 Venera 漫画源
- `KatoSred/Tsumiru-Venera`：Tsumiru 分支版：内置完全独立的 Venera 阅读器引擎
- `saber1008611/venera-configs`：Venera ?????(??)
- `Walter498/Venera-Max`：以 VeneraX 為基礎、按我們自己閱讀習慣深度改裝的漫畫閱讀器（栗子漫畫源優先）。加了什麼、修了什麼，全部寫在 README。
- `liucunlin86-coder/venera-sources`：Venera source repository
- `HHHHia/venera-mine`：my Venera comic-source mirror with local patches
- `sbajtl/massage-web-site`：Venera Massage Center - Built site
- `Nakami003/Fujyoshi-VeneraNext`：Fujyoshi's VeneraNext Comic Sources
- `lll152872/venera-lll`：venera 二次开发：无缝跨章阅读、书源隐藏、快捷搜索、追更检测优化、
- `zmf678/venera-sources`：Venera 漫画源整合：148 个去重源，index.json 一键订阅
- `qhu91it/h3r0-venera-configs`：My custom config for venera
- `wnzmb/venera-configs-wujiajun`：Venera 漫画源：nhentai / e-hentai / hitomi，指向自建 Cloudflare Worker 反代
- `ACGNnsj/venera-unified-configs`：Self-hosted source catalog and configs for venera-unified (B4)
- `nobug-project/venera-configs`：
- `zzu8493-debug/venera-configs`：
- `Day-Day-S-t-u-d-y/venera-configs-custom`：
- `clxin43/venera-my-configs`：public
- `StevenSun121/venera-configs`：
- `yemaoziben/venera-sources`：Venera 漫画源（44 个，含检测报告）
- `liuhuahuaaa/venera-sources`：Venera 漫画源列表：42 个源，含自制动漫啦源
- `yanyi05/venera-sources`：Personal JavaScript sources for VeneraNext
- `fuluoydebende/venera-manga-sources`：Venera manga sources (fixed) - 33 sources + index.json, ready to import in Venera
- `yuanshenmingri/venera-comick-sources`：Venera ???:Comick ??(69 ?)+ MangaDex v2.0
- `huang7hb-pixel/venera-next-sources-`：
- `kkiki11/venera-comic-sources`：Personal Venera comic source JavaScript files
- `amenoshigure/venera-sources`：嗨皮漫画源
- `daodao0326/venera`：漫画源
- `will040124-ctrl/LightReader`：轻阅：Kotlin / Jetpack Compose 小说、漫画与文档阅读器，支持 Venera 风格漫画源
- `940440952/comic-sources`：双生态漫画源：Venera / VeneraNext / VeneraPlus JavaScript + Aidoku Rust/WASM；目前维护 manhuazhan.com。
- `yanxiangwang521-ui/venera-fix-source-`：Venera修复漫画源
- `shimixihao-bit/Venera-`：分别是81个漫画源和一点非漫画的源，还有一个是GPT改的拷贝漫画修改版，原版导入不进去Venera-next
- `fuluoydebende/venera-hipmh-source`：Venera 漫画源 - 嬉皮漫畫 hipmh v1.0.2 (API 驱动修复版)
- `dororo42/EZVenera4KO`：EZVenera/Venera JS 漫画源移植层 for KOReader (LuaJIT + quickjs-ng)
- `handahao666-boop/venera`：这是一个自己开发的venera漫画源仓库
- `Pinellia451/Venera-local`：将本地漫画做成venera可导入的局域网漫画源
- `Kiastr/Venera-SSR`：A manga viewer.support realtime Coloring  and Anime4kSR and OCR translation.All running locally./ 一个支持不同漫画源,阅读实时,本地黑白漫画上色，anime4k超分辨率，本地ocr翻译的改版漫画阅读器
- `Jieless55/venera-megacomicxadult`：R18漫画源

另有 35 个搜索结果既没有漫画源索引 index.json，也没有 ComicSource 脚本，已从名单滤掉；无法判断的仓库照常列出。
