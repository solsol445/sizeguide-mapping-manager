# CK 사이즈표 생성 API

엑셀 파일을 처리하여 CK 사이즈표 HTML을 생성하고 MongoDB에 업로드하는 REST API 서버입니다.

## 서버 정보

- **기본 포트**: `4010`
- **서버 주소**: `http://1.201.175.45:4010` (서버)
- **로컬 주소**: `http://localhost:4010` (로컬)

## 설치 및 실행

### 1. 패키지 설치

```powershell
cd code
pip install -r requirements.txt
```

### 2. 서버 실행

```powershell
python app.py
```

서버가 `http://localhost:4010`에서 실행됩니다.

## API 엔드포인트

### 1. 헬스 체크

**GET** `/health`

서버 상태 및 MongoDB 연결 상태 확인

**요청:**
```bash
curl http://localhost:4010/health
```

**응답 예시:**
```json
{
  "status": "ok",
  "mongodb_connected": true
}
```

---

### 2. API 가이드 조회

**POST** `/api/guide`

전체 API 사용 가이드 반환

**요청:**
```bash
curl -X POST http://localhost:4010/api/guide \
  -H "Content-Type: application/json" \
  -d '{}'
```

**응답:** 전체 API 엔드포인트 정보 반환

---

### 3. 로그 조회

**POST** `/api/log`

로그 파일 내용 조회

**요청 Body:**
```json
{
  "log_type": "success",
  "date": "20260121"
}
```

**파라미터:**
- `log_type` (필수): `"success"` 또는 `"fail"`
- `date` (선택): 날짜 (YYYYMMDD 형식), 없으면 오늘 날짜

**요청 예시:**
```bash
curl -X POST http://localhost:4010/api/log \
  -H "Content-Type: application/json" \
  -d '{"log_type": "success", "date": "20260121"}'
```

**응답 예시:**
```json
{
  "success": true,
  "data": {
    "log_type": "success",
    "date": "20260121",
    "file_path": "log/20260121/success.log",
    "total_lines": 1593,
    "content": "...",
    "lines": ["...", "..."]
  }
}
```

---

### 4. MongoDB 업로드 가이드

**GET/POST** `/api/mongodb/upload/guide`

MongoDB 업로드 API 전용 가이드 반환

**요청:**
```bash
curl http://localhost:4010/api/mongodb/upload/guide
```

**응답:** MongoDB 업로드 API 상세 가이드

---

### 5. 엑셀 파일 처리 및 MongoDB 업로드 ⭐ (메인 API)

**POST** `/api/mongodb/upload`

엑셀 파일을 처리하여 HTML 사이즈표를 생성하고 MongoDB에 업로드

#### 방식 1: 파일 직접 업로드 (권장)

**Content-Type:** `multipart/form-data`

**요청 Body:**
- `file` (File): 엑셀 파일
- `database_name` (Text): MongoDB 데이터베이스 이름
- `collection_name` (Text): MongoDB 컬렉션 이름
- `clear_existing` (Text, 선택): `"true"` 또는 `"false"` (기본값: false)

**Postman 설정:**
1. Method: `POST`
2. URL: `http://1.201.175.45:4010/api/mongodb/upload`
3. Body → form-data 선택
4. 필드 추가:
   - `file`: 타입 `File`, 파일 선택
   - `database_name`: 타입 `Text`, 값: `test_jw`
   - `collection_name`: 타입 `Text`, 값: `ck`
   - `clear_existing`: 타입 `Text`, 값: `false` (선택사항)

**JavaScript (Fetch API):**
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('database_name', 'test_jw');
formData.append('collection_name', 'ck');
formData.append('clear_existing', 'false'); // 선택사항

fetch('http://1.201.175.45:4010/api/mongodb/upload', {
  method: 'POST',
  body: formData
})
.then(res => res.json())
.then(data => console.log(data));
```

#### 방식 2: URL로 엑셀 파일 제공

**Content-Type:** `application/json`

**요청 Body:**
```json
{
  "excel_url": "https://example.com/file.xlsx",
  "database_name": "test_jw",
  "collection_name": "ck",
  "clear_existing": false
}
```

#### 방식 3: 서버 파일 경로 사용

**Content-Type:** `application/json`

**요청 Body:**
```json
{
  "file_path": "xlsx/in/사이즈표.xlsx",
  "database_name": "test_jw",
  "collection_name": "ck",
  "clear_existing": false
}
```

**응답 예시 (성공):**
```json
{
  "success": true,
  "message": "업로드 완료",
  "data": {
    "uploaded_count": 197,
    "total_documents": 197,
    "total_products": 197,
    "success_count": 197,
    "fail_count": 0,
    "database": "test_jw",
    "collection": "ck",
    "excel_url": null,
    "file_path": null
  }
}
```

**응답 예시 (오류):**
```json
{
  "success": false,
  "message": "잘못된 요청입니다. 필수 필드를 확인해주세요.",
  "error_details": {
    "missing_fields": ["database_name"],
    "received_fields": ["file", "collection_name"],
    "required_fields": {
      "database_name": "MongoDB 데이터베이스 이름 (필수)",
      "collection_name": "MongoDB 컬렉션 이름 (필수)",
      "excel_url 또는 file_path": "엑셀 파일 경로 (필수, 둘 중 하나)"
    }
  }
}
```

**옵션 설명:**
- `clear_existing`: `true`로 설정하면 업로드 전에 해당 컬렉션의 모든 문서를 삭제합니다
- 같은 `ref` 값이 있으면 자동으로 덮어쓰기(upsert)됩니다

## 사용 예시

### cURL

#### 파일 업로드 방식
```bash
curl -X POST http://1.201.175.45:4010/api/mongodb/upload \
  -F "file=@/path/to/사이즈표.xlsx" \
  -F "database_name=test_jw" \
  -F "collection_name=ck" \
  -F "clear_existing=false"
```

#### URL 방식
```bash
curl -X POST http://1.201.175.45:4010/api/mongodb/upload \
  -H "Content-Type: application/json" \
  -d '{
    "excel_url": "https://example.com/file.xlsx",
    "database_name": "test_jw",
    "collection_name": "ck",
    "clear_existing": false
  }'
```

#### 서버 파일 경로 방식
```bash
curl -X POST http://1.201.175.45:4010/api/mongodb/upload \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "xlsx/in/사이즈표.xlsx",
    "database_name": "test_jw",
    "collection_name": "ck"
  }'
```

### Python

#### 파일 업로드 방식
```python
import requests

with open('사이즈표.xlsx', 'rb') as f:
    files = {'file': f}
    data = {
        'database_name': 'test_jw',
        'collection_name': 'ck',
        'clear_existing': 'false'
    }
    response = requests.post(
        'http://1.201.175.45:4010/api/mongodb/upload',
        files=files,
        data=data
    )
    result = response.json()
    print(result)
```

#### URL 방식
```python
import requests

response = requests.post(
    'http://1.201.175.45:4010/api/mongodb/upload',
    json={
        'excel_url': 'https://example.com/file.xlsx',
        'database_name': 'test_jw',
        'collection_name': 'ck',
        'clear_existing': False
    }
)
result = response.json()
print(result)
```

### JavaScript (Fetch API)

```javascript
// 파일 업로드
const formData = new FormData();
formData.append('file', document.getElementById('fileInput').files[0]);
formData.append('database_name', 'test_jw');
formData.append('collection_name', 'ck');
formData.append('clear_existing', 'false');

fetch('http://1.201.175.45:4010/api/mongodb/upload', {
  method: 'POST',
  body: formData
})
.then(res => res.json())
.then(data => console.log(data))
.catch(err => console.error(err));
```

### React 예시

```javascript
const handleUpload = async (event) => {
  const file = event.target.files[0];
  const formData = new FormData();
  
  formData.append('file', file);
  formData.append('database_name', 'test_jw');
  formData.append('collection_name', 'ck');
  formData.append('clear_existing', 'false');
  
  try {
    const response = await fetch('http://1.201.175.45:4010/api/mongodb/upload', {
      method: 'POST',
      body: formData
    });
    const result = await response.json();
    console.log(result);
  } catch (error) {
    console.error('Error:', error);
  }
};
```

## MongoDB 문서 구조

각 문서는 다음 구조를 가집니다:

```json
{
  "ref": "4LB305G",
  "html": "<table>...</table>",
  "created_at": "2026-01-21T10:00:00",
  "updated_at": "2026-01-21T10:00:00"
}
```

- `ref`: 상품 코드 (HTML 파일명에서 추출)
- `html`: 생성된 HTML 사이즈표 전체 내용
- `created_at`: 문서 생성 시간 (ISO 형식)
- `updated_at`: 문서 업데이트 시간 (ISO 형식)

## 주요 기능

1. **엑셀 파일 처리**: 원본 엑셀 파일을 정렬된 형식으로 변환
2. **HTML 생성**: 상품별로 HTML 사이즈표 생성
3. **MongoDB 업로드**: HTML 사이즈표를 MongoDB에 업로드
4. **Upsert 지원**: 같은 `ref` 값이 있으면 자동으로 덮어쓰기
5. **일괄 삭제**: `clear_existing=true`로 기존 컬렉션 전체 삭제 가능

## 로그 파일

- 성공 로그: `log/YYYYMMDD/success.log`
- 실패 로그: `log/YYYYMMDD/fail.log`

각 요청마다 날짜별 폴더에 로그가 기록됩니다.

## 출력 파일

- 변환된 엑셀: `xlsx/out/사이즈표_정렬.xlsx`
- HTML 사이즈표: `xlsx/out/html/{상품코드}_size_chart.html`

## 오류 처리

API는 다음 오류 상황을 처리합니다:

1. **400 Bad Request**: 필수 필드 누락 또는 잘못된 요청
2. **404 Not Found**: 파일을 찾을 수 없음
3. **500 Internal Server Error**: 서버 내부 오류

오류 응답에는 상세한 오류 정보와 가이드 링크가 포함됩니다.

## 추가 리소스

- **Postman 가이드**: `code/POSTMAN_GUIDE.md` 참고
- **API 가이드 API**: `POST /api/guide` 호출
- **MongoDB 업로드 가이드**: `GET/POST /api/mongodb/upload/guide` 호출
