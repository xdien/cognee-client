# Cognee MCP Client

Một MCP (Model Context Protocol) client để tương tác với Cognee API server.

## Cài đặt

1. Cài đặt các dependencies:
```bash
pip install requests urllib3 fastapi uvicorn
```

2. Thiết lập biến môi trường:
```bash
export COGNEE_API_URL="http://localhost:8000"
export COGNEE_API_KEY="your-secret-api-key"
export COGNEE_REQUEST_TIMEOUT="30"  # Timeout cho HTTP requests (giây), mặc định: 30
```

## Sử dụng

### Chạy Cognee API Server
```bash
python server.py
```
Server sẽ chạy trên `http://localhost:8000`

### Chạy MCP Client
```bash
python cognee_mcp_server.py
```

## Các Tools có sẵn

### 1. add_data
Thêm dữ liệu text vào Cognee knowledge base
- **text** (required): Dữ liệu text cần thêm
- **dataset** (optional): Tên dataset

### 2. search
Tìm kiếm trong Cognee knowledge base
- **query** (required): Câu truy vấn tìm kiếm
- **search_type** (optional): Loại tìm kiếm (mặc định: "GRAPH_COMPLETION")
- **datasets** (optional): Danh sách datasets để tìm kiếm
- **top_k** (optional): Số kết quả trả về (mặc định: 5)

### 3. cognify
Xử lý dữ liệu trong Cognee
- **datasets** (optional): Danh sách datasets cần xử lý

### 4. create_dataset
Tạo dataset mới
- **dataset_name** (required): Tên dataset

### 5. list_datasets
Liệt kê tất cả datasets

### 6. delete_dataset
Xóa dataset
- **dataset_name** (required): Tên dataset cần xóa

### 7. get_config
Lấy cấu hình hiện tại của Cognee

### 8. update_config
Cập nhật cấu hình Cognee
- **llm** (optional): Cấu hình LLM
- **vector_db** (optional): Cấu hình vector database

### 9. prune_data
Dọn dẹp dữ liệu hoặc hệ thống
- **type** (optional): Loại dọn dẹp "data" hoặc "system" (mặc định: "data")

### 10. get_search_types
Lấy danh sách các loại tìm kiếm có sẵn

## Cấu trúc Files

- `server.py`: FastAPI server cung cấp REST API cho Cognee
- `cognee_mcp_server.py`: MCP client tương tác với server
- `cognee_client.py`: Client library (nếu có)

## Ví dụ sử dụng

### Thêm dữ liệu
```json
{
  "method": "tools/call",
  "params": {
    "name": "add_data",
    "arguments": {
      "text": "This is some sample data",
      "dataset": "my_dataset"
    }
  }
}
```

### Tìm kiếm
```json
{
  "method": "tools/call",
  "params": {
    "name": "search",
    "arguments": {
      "query": "sample data",
      "search_type": "GRAPH_COMPLETION",
      "top_k": 10
    }
  }
}
```

### Xử lý dữ liệu
```json
{
  "method": "tools/call",
  "params": {
    "name": "cognify",
    "arguments": {
      "datasets": ["my_dataset"]
    }
  }
}
```

## Lưu ý

- Đảm bảo server đang chạy trước khi sử dụng MCP client
- Kiểm tra biến môi trường `COGNEE_API_URL` và `COGNEE_API_KEY` đã được thiết lập đúng
- MCP client sử dụng JSON-RPC 2.0 protocol để giao tiếp