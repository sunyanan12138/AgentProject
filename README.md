# AgentProject
基于 Agent、Rag、LangChain 的智能客服项目，回答扫地机器人与扫拖一体机场景，支持知识库问、故障排查、维护建议、天气辅助判断和用户使用报告生成。

主要功能：
支持多轮对话，历史消息一并传入 Agent。
基于本地知识库进行 RAG 检索与总结。
支持报告场景的动态提示词切换。
支持读取外部用户记录，生成个人使用报告。
支持查询真实天气，辅助给出使用建议。
支持展示知识库引用来源，并可展开查看命中的本地知识片段。
支持在页面中直接清空会话、重建知识库。
支持知识库文本清洗、FAQ 问答切分、结构化切块和增量同步。



项目结构：
app.py Streamlit 前端入口，负责聊天界面、历史记录查询、会话管理。

agent/react_agent.py Agent 构建入口，封装模型、提示词、中间件和工具注册。

agent/tools/agent_tools.py   agent业务工具定义，包括：
知识库检索总结
实时用户地址查询
实时天气查询
用户画像、可用月份、最近一期记录、指定月份报告读取

agent/tools/middleware.py 中间件逻辑，包括工具监控、模型调用前日志和报告场景的动态提示词切换。

rag/vector_store.py 知识库入库和向量库管理，负责：

文档加载
文本清洗
FAQ 问答拆分
切块
向量化
manifest 增量同步
陈旧切片清理
向量库重建

rag/rag_service.py RAG 检索和总结服务，负责：
查询改写
扩召回
轻量重排
参考来源整理
检索异常恢复

config/ 项目配置目录：

rag.yaml：模型配置
chroma.yaml：向量库和切块配置
prompt.yaml：提示词路径配置
agent.yaml：外部用户数据配置


prompts/ 提示词目录：

main_prompt.txt
rag_summarize.txt
report_prompt.txt
data/ 本地知识库目录，支持递归扫描子目录。

data/external/records.csv 用户使用记录数据源，用于报告类场景。

storage/ 向量库存储目录。

storage/knowledge_manifest.json 知识库 manifest 文件，记录每个来源文件的 md5、切片数和更新时间。

logs/ 运行日志目录。

知识库机制
入库流程：
递归扫描 data/ 目录下的可用文件。
根据文件类型读取内容。
对文本做清洗，统一换行和空白。
对 FAQ / 100问 类文档优先按“问题-答案”结构切分。
按 txt/pdf 使用不同的切块参数。
为每个 chunk 生成稳定 ID： source + chunk_index + content_hash
写入 Chroma 向量库。
同步更新 storage/knowledge_manifest.json。
增量同步逻辑
文件未变化：跳过入库。
文件已更新：删除旧切片，重新切块并写入。
文件已删除：清理向量库中残留的旧切片。
首次运行或 manifest 缺失：自动按当前文件状态重建同步信息。
检索增强逻辑
当前 RAG 已做的增强包括：

查询规范化
常见口语问法扩展
扩召回
轻量重排
引用来源整理
适合的问题类型包括：

选购建议
故障排查
使用技巧
维护保养
场景适配
已接入工具
1. 知识库工具
rag_summarize(query) 从本地知识库检索资料并总结返回。
2. 天气工具
get_weather(city) 基于 Open-Meteo 查询实时天气，不需要额外 API Key。
3. 会话/用户信息工具
get_user_location() 读取当前会话绑定城市。

get_user_id() 读取当前会话绑定用户 ID。

默认不会随机编造城市或用户 ID。

4. 报告相关工具
get_current_month() 获取当前月份。

list_report_months(user_id) 获取某个用户有哪些可查询月份。

fetch_latest_external_data(user_id) 获取某个用户最近一期记录。

get_user_profile(user_id) 获取某个用户的基础画像和最近记录摘要。

fetch_external_data(user_id, month) 获取某个用户指定月份的使用记录。

fill_context_for_report() 为报告生成场景注入上下文标记。

前端交互能力
当前页面支持以下能力：

聊天输入
快捷问题按钮
历史消息展示
结构化引用来源展示
来源片段预览
清空会话
重建知识库
