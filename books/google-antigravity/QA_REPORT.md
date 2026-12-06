# 质量检查报告

检查日期：2026-12-06。

## 本地内容与结构

- 最终 Markdown 阅读版：21,573 个字符、92 个标题、16 张图片，全部图片链接有效。
- 作者统一为“李钊”，出版单位为“若谷书房”；副标题包含“谷歌反重力”。
- 公开资源只使用两张已遮挡账户信息的设置页副本，不包含未遮挡的原始设置截图。
- 实操案例核验到应用回答、磁盘文件与 Review 差异视图；未将浏览器按钮交互写成已通过测试。

## PDF

- 共 55 页，未检出空白页。
- 元数据标题为《Google Antigravity 2.0 实机操作全书》，作者为“李钊”。
- 初版已查看全部 55 页联系表；封面修订后重新构建并渲染全部 55 页，复核新版封面、扉页、出版信息页以及首尾联系表。
- 封面已去掉“实机截图版”和日期，增加“若谷书房”与“内容来自全人类的智慧，感谢AI的高效率整合”。扉页、出版信息页及元数据中的原书日期保留。
- 未见封面文字裁切、正文重叠、缺字或意外空白页。

## EPUB

- 40 个 manifest 项、92 个导航链接。
- 23 个 XML／XHTML 文件解析通过，内部文件链接与锚点均有效。
- ZIP 完整性通过，首个成员为未压缩的 `mimetype`，内容正确。
- 已检查 OPF、扉页和关键章节 XHTML；未在 Apple Books、Kindle 等独立 EPUB 阅读器中实测。

## 发布附件

本地生成 `google-antigravity.pdf`、`google-antigravity.epub`、`google-antigravity-markdown.zip` 与 `SHA256SUMS.txt`。Markdown 离线包包含 17 个文件，ZIP 完整性通过。

## GitHub 发布核验

- [google-antigravity-v1.0 Release](https://github.com/njxshr/ruogu-books/releases/tag/google-antigravity-v1.0) 已于 2026-12-06 正式发布，非草稿、非预发布；标签指向提交 `d86921fa429c7ba1707683cd43c1b04688b5f3f2`。
- 四份附件均通过公开接口确认状态为 `uploaded`；重新下载后，文件大小、SHA-256 及逐字节比较均与本地一致：

| 附件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| `google-antigravity.pdf` | 4,655,660 | `e8698143dac03bf73da3f9d88f8a03d18c8859e1c742d93ab87753bedf66c817` |
| `google-antigravity.epub` | 2,425,599 | `00e32e29ca628dfd7672171ed3704d3c4ba7e717f46afeb77cb48427db3286a6` |
| `google-antigravity-markdown.zip` | 2,048,541 | `12ada75b7a7c177da86d1697d36f871a0e9ea47926395abd852d3a002f20e6eb` |
| `SHA256SUMS.txt` | 277 | `684e7918884d41cc6fb790b5c89917df5e22c4ebf1d90e708bd12b69bad36c98` |

- 封面补齐提交 `dec3f6524a3b00ad7779d8888a4484fb1aa91410` 的远端 Git 树未截断；本书 43 个目录文件和根目录 5 个更新文件，共 48 个目标文件的 Git blob SHA 及大小均与该核验时点的本地文件一致。
