"""
文档分块模块
"""
import re
from typing import List, Dict, Any
from pathlib import Path
from docx import Document
from PyPDF2 import PdfReader
import markdown
import config


class DocumentChunker:
    """文档分块器"""
    
    def __init__(
        self,
        chunk_size: int = config.CHUNK_SIZE,
        chunk_overlap: int = config.CHUNK_OVERLAP,
        strategy: str = config.CHUNK_STRATEGY
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.strategy = strategy
    
    def load_document(self, file_path: Path) -> str:
        """加载文档内容"""
        suffix = file_path.suffix.lower()
        
        if suffix == ".txt":
            return self._load_txt(file_path)
        elif suffix == ".docx":
            return self._load_docx(file_path)
        elif suffix == ".pdf":
            return self._load_pdf(file_path)
        elif suffix == ".md":
            return self._load_markdown(file_path)
        else:
            raise ValueError(f"Unsupported format: {suffix}")
    
    def _load_txt(self, file_path: Path) -> str:
        """加载TXT文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _load_docx(self, file_path: Path) -> str:
        """加载DOCX文件"""
        doc = Document(file_path)
        return '\n'.join([p.text for p in doc.paragraphs if p.text.strip()])
    
    def _load_pdf(self, file_path: Path) -> str:
        """加载PDF文件"""
        reader = PdfReader(str(file_path))
        texts = []
        for page in reader.pages:
            text = page.extract_text()
            if text.strip():
                texts.append(text)
        return '\n'.join(texts)
    
    def _load_markdown(self, file_path: Path) -> str:
        """加载Markdown文件（转为纯文本）"""
        with open(file_path, 'r', encoding='utf-8') as f:
            md_text = f.read()
        # 移除markdown标记，保留纯文本
        html = markdown.markdown(md_text)
        text = re.sub(r'<[^>]+>', '', html)
        return text
    
    def chunk_document(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """将文档分块"""
        if self.strategy == "fixed":
            return self._chunk_fixed(text, metadata)
        elif self.strategy == "semantic":
            return self._chunk_semantic(text, metadata)
        elif self.strategy == "recursive":
            return self._chunk_recursive(text, metadata)
        else:
            raise ValueError(f"Unknown strategy: {self.strategy}")
    
    def _chunk_fixed(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """固定大小分块"""
        chunks = []
        text_len = len(text)
        start = 0
        chunk_idx = 0
        
        while start < text_len:
            end = start + self.chunk_size
            chunk_text = text[start:end]
            
            chunk = {
                "text": chunk_text,
                "chunk_index": chunk_idx,
                "start": start,
                "end": min(end, text_len),
                "metadata": metadata or {}
            }
            chunks.append(chunk)
            
            start += self.chunk_size - self.chunk_overlap
            chunk_idx += 1
        
        return chunks
    
    def _chunk_semantic(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """语义分块（按段落和句子）"""
        chunks = []
        chunk_idx = 0
        
        # 按段落分割
        paragraphs = re.split(r'\n\n+', text)
        
        current_chunk = ""
        start_pos = 0
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # 如果当前块加上新段落超过大小
            if len(current_chunk) + len(para) > self.chunk_size and current_chunk:
                chunk = {
                    "text": current_chunk.strip(),
                    "chunk_index": chunk_idx,
                    "start": start_pos,
                    "end": start_pos + len(current_chunk),
                    "metadata": metadata or {}
                }
                chunks.append(chunk)
                
                # 重叠部分
                overlap_text = current_chunk[-self.chunk_overlap:] if len(current_chunk) > self.chunk_overlap else current_chunk
                current_chunk = overlap_text + "\n" + para
                start_pos += len(current_chunk) - len(overlap_text)
                chunk_idx += 1
            else:
                if current_chunk:
                    current_chunk += "\n\n" + para
                else:
                    current_chunk = para
                    start_pos = text.find(para)
        
        # 最后一个块
        if current_chunk:
            chunk = {
                "text": current_chunk.strip(),
                "chunk_index": chunk_idx,
                "start": start_pos,
                "end": start_pos + len(current_chunk),
                "metadata": metadata or {}
            }
            chunks.append(chunk)
        
        return chunks
    
    def _chunk_recursive(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """递归分块（按分隔符层级）"""
        chunks = []
        
        def split_recursive(text: str, separators: List[str], start_pos: int = 0) -> List[str]:
            """递归分割"""
            if not text or not separators:
                return [text] if text else []
            
            sep = separators[0]
            remaining_seps = separators[1:]
            
            if sep == "":
                # 按字符分割
                return [text[i:i+self.chunk_size] for i in range(0, len(text), self.chunk_size)]
            
            # 按当前分隔符分割
            parts = text.split(sep)
            
            result = []
            current = ""
            
            for part in parts:
                # 加上分隔符
                test_text = current + sep + part if current else part
                
                if len(test_text) <= self.chunk_size:
                    current = test_text
                else:
                    if current:
                        result.append(current)
                    
                    # 如果单个part太大，继续递归分割
                    if len(part) > self.chunk_size:
                        sub_parts = split_recursive(part, remaining_seps)
                        result.extend(sub_parts)
                        current = ""
                    else:
                        current = part
            
            if current:
                result.append(current)
            
            return result
        
        # 执行递归分割
        splits = split_recursive(text, config.CHINESE_SEPARATORS)
        
        # 添加重叠和元数据
        for i, split in enumerate(splits):
            if not split.strip():
                continue
            
            # 添加重叠
            if i > 0 and self.chunk_overlap > 0:
                prev_text = splits[i-1]
                overlap = prev_text[-self.chunk_overlap:] if len(prev_text) > self.chunk_overlap else prev_text
                split = overlap + split
            
            chunk = {
                "text": split.strip(),
                "chunk_index": i,
                "start": 0,  # 递归模式下位置不精确
                "end": len(split),
                "metadata": metadata or {}
            }
            chunks.append(chunk)
        
        return chunks
    
    def process_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """处理单个文件"""
        print(f"Processing: {file_path.name}")
        
        # 加载文档
        text = self.load_document(file_path)
        
        # 基本元数据
        metadata = {
            "source": file_path.name,
            "format": file_path.suffix,
            "size": len(text)
        }
        
        # 分块
        chunks = self.chunk_document(text, metadata)
        
        print(f"  ✓ {len(chunks)} chunks created")
        return chunks
    
    def process_directory(self, data_dir: Path) -> List[Dict[str, Any]]:
        """处理整个目录"""
        all_chunks = []
        
        files = [
            f for f in data_dir.iterdir()
            if f.is_file() and f.suffix.lower() in config.SUPPORTED_FORMATS
        ]
        
        print(f"\nFound {len(files)} documents")
        print("=" * 50)
        
        for file_path in files:
            try:
                chunks = self.process_file(file_path)
                all_chunks.extend(chunks)
            except Exception as e:
                print(f"  ✗ Error: {e}")
        
        print("=" * 50)
        print(f"Total: {len(all_chunks)} chunks\n")
        
        return all_chunks


if __name__ == "__main__":
    # 测试
    chunker = DocumentChunker(chunk_size=500, chunk_overlap=100, strategy="recursive")
    
    test_file = Path("data/劳动法_20181229.txt")
    if test_file.exists():
        chunks = chunker.process_file(test_file)
        print(f"\nFirst chunk preview:")
        print(chunks[0]["text"][:200])
