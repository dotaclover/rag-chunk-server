@echo off
echo Building RAG Index from documents...
echo.

REM 从外部数据目录复制文档
echo Copying documents from C:\code\others\ai-rag-demo\data...
if not exist data mkdir data
copy "C:\code\others\ai-rag-demo\data\*.txt" data\
copy "C:\code\others\ai-rag-demo\data\*.docx" data\
echo.

echo Building index with recursive chunking strategy...
python indexer.py --data data --output index --strategy recursive --chunk-size 500 --chunk-overlap 100
echo.

echo Done!
pause
