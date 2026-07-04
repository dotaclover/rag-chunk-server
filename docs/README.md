# 文档索引

本目录包含ACFlow RAG Chunk项目的详细文档。

## 📚 文档列表

### [QUICKSTART.md](QUICKSTART.md)
**快速开始指南**

详细的安装、配置和使用说明，包括：
- 完整的安装步骤
- 数据准备方法
- 索引构建详解
- API使用示例
- 常见问题解答

**适合**: 首次使用者、需要详细步骤的开发者

---

### [COMPARISON.md](COMPARISON.md)
**RAG方案对比分析**

深入对比JSONL方案和Chunk方案，包括：
- 两种方案的详细对比
- 分块策略分析
- 性能指标对比
- 实际案例分析
- 使用场景建议
- 技术栈对比
- 成本分析

**适合**: 架构师、技术决策者、需要选型参考的开发者

---

### [TEST_RESULTS.md](TEST_RESULTS.md)
**完整测试报告**

详细的测试过程和结果，包括：
- 测试环境配置
- 基础功能测试
- 搜索质量测试
- 对比测试结果
- 性能测试数据
- Web界面测试
- 已知问题和优化建议

**适合**: QA工程师、需要了解系统性能的开发者

---

### [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
**快速参考卡片**

常用命令和配置速查，包括：
- 一键启动命令
- 常用命令清单
- API快速测试
- 配置参数说明
- 故障排除指南
- 性能调优建议

**适合**: 日常使用、需要快速查找命令的开发者

---

### [DATA_CLEANUP.md](DATA_CLEANUP.md)
**数据清理报告**

详细的数据去重和优化过程，包括：
- 清理前后对比
- 性能改善数据
- 搜索质量验证
- 数据管理建议

**适合**: 运维人员、需要了解优化过程的开发者

---

## 🗂️ 阅读顺序建议

### 新手用户
1. **README.md** (项目根目录) - 了解项目概况
2. **QUICKSTART.md** - 跟随详细步骤完成安装和测试
3. **QUICK_REFERENCE.md** - 记录常用命令

### 技术评估
1. **README.md** (项目根目录) - 快速了解特性
2. **COMPARISON.md** - 深入了解技术方案差异
3. **TEST_RESULTS.md** - 评估性能和质量指标

### 日常开发
1. **QUICK_REFERENCE.md** - 查找常用命令
2. **TEST_RESULTS.md** - 参考测试用例和已知问题

---

## 📖 其他资源

### 主要文件
- **[../README.md](../README.md)** - 项目主文档（包含快速开始）
- **[../config.py](../config.py)** - 配置文件参考
- **[../requirements.txt](../requirements.txt)** - Python依赖清单

### 测试脚本
- **[../test_search.py](../test_search.py)** - 基础搜索测试
- **[../compare_test.py](../compare_test.py)** - JSONL vs Chunk对比测试

### 启动脚本
- **[../build_index.bat](../build_index.bat)** - 一键构建索引
- **[../start.bat](../start.bat)** - 一键启动服务

---

## 🔗 相关项目

- **acflow-embeding** (9092) - Embedding向量生成服务
- **acflow-rag** (9093) - JSONL版本的RAG服务
- **go-agent-studio** (9090) - 主Agent服务

---

## 💡 文档贡献

发现文档问题或有改进建议？欢迎：
1. 提交Issue
2. 创建Pull Request
3. 联系项目维护者

---

**文档版本**: 1.0.0  
**最后更新**: 2026-07-04
