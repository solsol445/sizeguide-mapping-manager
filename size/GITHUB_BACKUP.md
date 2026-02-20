# GitHub 백업 가이드

## 1단계: Git 저장소 확인

```powershell
# 현재 Git 상태 확인
git status

# 원격 저장소 확인
git remote -v
```

## 2단계: 변경사항 커밋

```powershell
# 모든 변경사항 추가
git add .

# 커밋 메시지 작성
git commit -m "항목 정렬 기능 추가: 어깨너비/가슴단면/소매길이/총장, 허리단면/엉덩이단면 등 정렬 규칙 적용"

# 또는 간단한 메시지
git commit -m "항목 정렬 기능 추가"
```

## 3단계: GitHub에 푸시

```powershell
# 메인 브랜치에 푸시
git push origin main

# 또는 현재 브랜치에 푸시
git push origin HEAD
```

## 4단계: 새 브랜치 생성 후 푸시 (권장)

```powershell
# 새 브랜치 생성 및 전환
git checkout -b feature/item-sorting

# 변경사항 커밋
git add .
git commit -m "항목 정렬 기능 추가"

# 브랜치 푸시
git push origin feature/item-sorting
```

## 변경사항 요약

### 추가된 기능
- `sort_items_ck()` 함수 추가: 항목명 정렬 규칙 적용
  - 케이스 1: 어깨너비 → 가슴단면 → 소매길이 → 총장
  - 케이스 2: 허리단면 → 엉덩이단면 → 허벅지단면 → 밑단단면 → 밑위길이(앞) → 총길이 (F 건너뛰고 G)
  - 케이스 3: 허리단면 → 엉덩이단면 → 밑단단면 → 총길이
- `get_item_label()` 함수 추가: 항목명에 따른 라벨 할당 (총길이 → G)
- `format_number()` 함수 추가: 정수 값의 .0 제거 (41.0 → 41, 29.5 → 29.5 유지)

### 수정된 파일
- `04_ck/ck_size_chart_generator.py`: 항목 정렬 함수 추가 및 HTML 생성 함수에 적용
- `code/process_size_chart.py`: 숫자 포맷팅 함수 추가 및 사이즈/값 추출에 적용
- `code/services/excel_processor.py`: 숫자 포맷팅 함수 추가 및 사이즈/값 추출에 적용

## Git 저장소가 없는 경우

```powershell
# Git 초기화
git init

# .gitignore 파일 생성 (필요한 경우)
# log/, __pycache__/, *.pyc 등 제외

# 첫 커밋
git add .
git commit -m "Initial commit: CK 사이즈표 생성 API"

# GitHub에서 새 저장소 생성 후
git remote add origin https://github.com/사용자명/저장소명.git
git branch -M main
git push -u origin main
```
