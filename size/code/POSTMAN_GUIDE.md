# Postman 사용 가이드

CK 사이즈표 생성 API를 Postman으로 테스트하는 방법입니다.

## 1. 서버 실행

먼저 API 서버를 실행합니다:

```powershell
cd code
python app.py
```

서버가 `http://localhost:5000`에서 실행됩니다.

## 2. Postman 설정

### 엔드포인트 1: 헬스 체크

**요청 설정:**
- **Method**: `GET`
- **URL**: `http://localhost:5000/health`
- **Headers**: 없음
- **Body**: 없음

**예상 응답:**
```json
{
  "status": "ok",
  "mongodb_connected": true
}
```

---

### 엔드포인트 2: API 가이드

**요청 설정:**
- **Method**: `POST`
- **URL**: `http://localhost:5000/api/guide`
- **Headers**:
  - `Content-Type`: `application/json`
- **Body** (raw JSON):
```json
{}
```

또는 Body 없이 요청 가능

**예상 응답:**
```json
{
  "success": true,
  "guide": {
    "endpoints": {
      "GET /health": {...},
      "POST /api/mongodb/upload": {...},
      "POST /api/guide": {...},
      "POST /api/log": {...}
    }
  }
}
```

---

### 엔드포인트 3: 로그 조회

**요청 설정:**
- **Method**: `POST`
- **URL**: `http://localhost:5000/api/log`
- **Headers**:
  - `Content-Type`: `application/json`
- **Body** (raw JSON):
```json
{
  "log_type": "success",
  "date": "20260120"
}
```

**파라미터:**
- `log_type` (필수): `"success"` 또는 `"fail"`
- `date` (선택): 날짜 (YYYYMMDD 형식), 없으면 오늘 날짜

**예상 응답:**
```json
{
  "success": true,
  "data": {
    "log_type": "success",
    "date": "20260120",
    "file_path": "log/20260120/success.log",
    "total_lines": 598,
    "content": "...",
    "lines": [...]
  }
}
```

---

### 엔드포인트 4: MongoDB 업로드

**요청 설정:**
- **Method**: `POST`
- **URL**: `http://localhost:5000/api/mongodb/upload`
- **Headers**:
  - `Content-Type`: `application/json`
- **Body** (raw JSON):
```json
{
  "excel_url": "https://example.com/file.xlsx",
  "database_name": "my_database",
  "collection_name": "size_charts"
}
```

**파라미터:**
- `excel_url` (필수): 엑셀 파일 URL
- `database_name` (필수): MongoDB 데이터베이스 이름
- `collection_name` (필수): MongoDB 컬렉션 이름

**처리 과정:**
1. 엑셀 파일 다운로드
2. 엑셀 파일 변환 및 파싱
3. HTML 사이즈표 생성
4. MongoDB 문서 생성
5. MongoDB 업로드

**예상 응답:**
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
    "database": "my_database",
    "collection": "size_charts",
    "excel_url": "https://example.com/file.xlsx"
  }
}
```

## 3. Postman 스크린샷 가이드

### 요청 설정 화면 구성:

```
┌─────────────────────────────────────────┐
│ POST  http://localhost:5000/api/log     │
├─────────────────────────────────────────┤
│ Params | Authorization | Headers | Body │
├─────────────────────────────────────────┤
│ Headers 탭:                             │
│ Content-Type: application/json           │
├─────────────────────────────────────────┤
│ Body 탭:                                │
│ ○ none  ○ form-data  ○ x-www-form-url  │
│ ● raw   ○ binary     ○ GraphQL          │
│                                         │
│ [JSON ▼]                                │
│ ┌─────────────────────────────────────┐ │
│ │ {                                   │ │
│ │   "log_type": "success",           │ │
│ │   "date": "20260120"               │ │
│ │ }                                   │ │
│ └─────────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

## 4. 실제 사용 예시

### 예시 1: 오늘 날짜의 성공 로그 조회

```json
{
  "log_type": "success"
}
```

### 예시 2: 특정 날짜의 실패 로그 조회

```json
{
  "log_type": "fail",
  "date": "20260120"
}
```

### 예시 3: MongoDB 업로드

```json
{
  "excel_url": "https://example.com/path/to/file.xlsx",
  "database_name": "my_database",
  "collection_name": "size_charts"
}
```

## 5. Postman Collection 설정 (선택사항)

Postman Collection을 만들어서 저장하면 나중에 쉽게 재사용할 수 있습니다:

1. Postman에서 **New** → **Collection** 클릭
2. Collection 이름: "CK 사이즈표 API"
3. 각 엔드포인트를 Collection에 추가
4. **Save** 클릭

## 6. 환경 변수 설정 (선택사항)

환경 변수를 설정하면 URL을 쉽게 변경할 수 있습니다:

1. Postman 우측 상단의 **Environments** 클릭
2. **+** 버튼으로 새 Environment 생성
3. 변수 추가:
   - `base_url`: `http://localhost:5000`
4. 요청 URL에서 `{{base_url}}/api/log` 형식으로 사용

## 7. 테스트 스크립트 (선택사항)

Postman의 **Tests** 탭에서 응답 검증:

```javascript
// 응답 상태 코드 확인
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

// 응답 본문 확인
pm.test("Response has success field", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData).to.have.property('success');
});

// 성공 여부 확인
pm.test("Request was successful", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.success).to.eql(true);
});
```
