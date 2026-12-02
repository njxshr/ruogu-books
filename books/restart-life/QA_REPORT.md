# 《重启人生》成书检查报告

成书与最终检查日期：2026-12-02  
版本：第一版 · 1.0  
作者：李钊  
出版单位：若谷书房

## 检查对象

- 唯一主稿：`manuscript/book.md`
- 出版配置：`book.json`
- Markdown：`output/markdown/重启人生.md` 及同级 `assets/`
- PDF：`output/pdf/重启人生.pdf`
- EPUB：`output/epub/重启人生.epub`
- Release 附件：`release/` 下的 PDF、EPUB、Markdown 离线 ZIP 与 `SHA256SUMS.txt`

## 内容与结构检查

| 检查项 | 实际结果 |
| --- | --- |
| 章节结构 | 四部分、十二章、前言、结语和三个附录完整 |
| 主稿唯一性 | 正文集中于 `manuscript/book.md`，生成物由主稿和构建配置生成 |
| 来源边界 | 书内说明概念来源、原稿署名及引语未独立核验的范围 |
| 案例边界 | 示例和复合案例用于解释方法，不指向真实个人或经验证的效果数据 |
| 实践材料 | 一日工作单、明日启动卡、三十天行动与复盘模板及卡点速查完整 |
| 元数据 | 书名、作者“李钊”、出版单位“若谷书房”、日期和版本一致 |
| 正文图示 | 两张原创图示已收入 Markdown、PDF 与 EPUB |

## 自动校验与文件结果

- Markdown 阅读版：25,011 个字符，91 个标题，2 张正文图片。
- PDF：63 页，1,406,750 字节；未检出空白页；PDF 元数据作者为“李钊”。
- EPUB：696,926 字节；32 个 manifest 项，90 个导航链接。
- EPUB 的 29 个 XML 文件解析有效，120 个本地链接检查通过；`mimetype` 按规范未压缩。
- PDF、EPUB 与 Markdown 离线 ZIP 已生成 Release 附件，并计算 SHA-256。

| Release 附件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| `restart-life.pdf` | 1,406,750 | `ddd5c8f1208248df381439b9d5d0f6785b7c1ab2abc8ad13a14f2783cb50cb6a` |
| `restart-life.epub` | 696,926 | `29b798b79c798cc4ac9467760d79aa7811c1d9ae592bd0f392d95f2d51a2fe65` |
| `restart-life-markdown.zip` | 180,148 | `da95db434a765944e2ac987e28b4604304cee9a44f2f6155efdeb6d4fb1337f3` |
| `SHA256SUMS.txt` | 259 | `58c02a1612286c2d011798533ee766e1e059475617ad44308060a9e94c852ad7` |

## PDF 视觉检查

内容定稿后，已查看全部 63 页的联系表，并查看重点原页。统一署名为“李钊”后，重新生成并渲染 63 页，复查了封面、扉页和出版信息页。

- 所查页面中文与英文字符显示正常，封面与正文图示可见。
- 自动检查未检出空白页；视觉检查未发现缺字、黑块或明显裁切。
- 署名统一后的复查范围为封面、扉页和出版信息页，不将这次复查记为重新逐页人工查看全部 63 页。

## EPUB 检查范围

本次完成 EPUB 包结构、XML、manifest、导航和本地链接检查，未在 Apple Books、Kindle 或其他独立阅读器中实测，因此不宣称已经完成这些阅读器的兼容性与重排验证。

## 发布状态与远端核验

[restart-life-v1.0 Release](https://github.com/njxshr/ruogu-books/releases/tag/restart-life-v1.0) 已于 2026-12-02 正式发布，标签指向出版提交 `50b1d5a5743ee9d7e7fb85b5ad53ec8a7678ff54`。

发布前通过 GitHub 数据接口逐文件比较远端与本地：本次书籍及书房目录范围的 25 个目标文件，其 Git blob SHA 全部一致，书籍目录没有多余文件。发布后逐份下载 PDF、EPUB、Markdown 离线包和 `SHA256SUMS.txt`，四份附件的字节数、SHA-256 及逐字节比较均与本地一致。远端下载核验结果保存于本次发布工作记录 `tmp/restart-life-release-verification.json`。

## 范围限制

- 原稿引语未独立核验原始出版版本，模型在本书中作为反思工具使用。
- 示例与复合案例不构成真实人物经历、临床证据或效果承诺。
- 本书不替代心理治疗、医学诊断或其他合格专业服务。
