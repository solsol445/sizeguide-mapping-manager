# MongoDB 환경 변수 설정 가이드

MongoDB URI는 코드에 하드코딩하지 않고, Docker 실행 시 환경 변수로만 받습니다.

## MongoDB URI

```
mongodb://admin:virunInterPdpClouD%232025@3.36.118.9:27017/?directConnection=true&authSource=admin
```

## Docker 실행 방법

### 방법 1: docker run 명령어

```bash
docker run -d \
  -p 4010:4010 \
  -e MONGODB_URI="mongodb://admin:virunInterPdpClouD%232025@3.36.118.9:27017/?directConnection=true&authSource=admin" \
  -e PORT=4010 \
  -e FLASK_ENV=staging \
  -v $(pwd)/xlsx:/app/xlsx \
  -v $(pwd)/log:/app/log \
  ck-size-chart-api:staging
```

### 방법 2: docker-compose.yml 사용 (권장)

`deploy/docker-compose.yml` 파일:

```yaml
services:
  ck-size-chart-api-stg:
    image: ck-size-chart-api:staging
    container_name: ck-size-chart-api-stg
    restart: unless-stopped
    pull_policy: if_not_present
    ports:
      - "4010:4010"
    environment:
      - FLASK_ENV=staging
      - PORT=4010
      - MONGODB_URI=mongodb://admin:virunInterPdpClouD%232025@3.36.118.9:27017/?directConnection=true&authSource=admin
    volumes:
      - ./xlsx:/app/xlsx
      - ./log:/app/log

  ck-size-chart-api-prd:
    image: ck-size-chart-api:prod
    container_name: ck-size-chart-api-prd
    restart: unless-stopped
    pull_policy: if_not_present
    ports:
      - "4011:4011"
    environment:
      - FLASK_ENV=production
      - PORT=4011
      - MONGODB_URI=mongodb://admin:virunInterPdpClouD%232025@3.36.118.9:27017/?directConnection=true&authSource=admin
    volumes:
      - ./xlsx:/app/xlsx
      - ./log:/app/log
```

### 방법 3: .env 파일 사용 (더 안전)

`.env` 파일 생성:

```bash
# .env 파일
MONGODB_URI=mongodb://admin:virunInterPdpClouD%232025@3.36.118.9:27017/?directConnection=true&authSource=admin
PORT=4010
FLASK_ENV=staging
```

`docker-compose.yml` 수정:

```yaml
services:
  ck-size-chart-api-stg:
    image: ck-size-chart-api:staging
    container_name: ck-size-chart-api-stg
    restart: unless-stopped
    pull_policy: if_not_present
    ports:
      - "4010:4010"
    env_file:
      - .env
    environment:
      - PORT=4010
    volumes:
      - ./xlsx:/app/xlsx
      - ./log:/app/log
```

## 서버에서 실행

### 1. .env 파일 생성

```bash
cd /var/www/ck-size-chart-api/deploy
cat > .env << EOF
MONGODB_URI=mongodb://admin:virunInterPdpClouD%232025@3.36.118.9:27017/?directConnection=true&authSource=admin
PORT=4010
FLASK_ENV=staging
EOF
```

### 2. docker-compose.yml 확인

`deploy/docker-compose.yml` 파일에 `MONGODB_URI` 환경 변수가 포함되어 있는지 확인:

```yaml
environment:
  - MONGODB_URI=${MONGODB_URI}  # .env 파일에서 읽음
```

또는 직접 지정:

```yaml
environment:
  - MONGODB_URI=mongodb://admin:virunInterPdpClouD%232025@3.36.118.9:27017/?directConnection=true&authSource=admin
```

### 3. 컨테이너 실행

```bash
cd /var/www/ck-size-chart-api/deploy
docker compose up -d ck-size-chart-api-stg
```

### 4. 로그 확인

```bash
docker compose logs -f ck-size-chart-api-stg
```

"MongoDB 연결 성공" 메시지가 보이면 정상입니다.

## 환경 변수 누락 시 오류

환경 변수가 설정되지 않으면 다음과 같은 오류가 발생합니다:

```
MongoDB 연결 실패: MONGODB_URI 환경 변수가 설정되지 않았습니다. 
Docker 실행 시 환경 변수를 설정해주세요. 
예: docker run -e MONGODB_URI='mongodb://...' 또는 
docker-compose.yml에서 environment 섹션에 MONGODB_URI를 추가하세요.
```

## 보안 주의사항

- `.env` 파일은 `.gitignore`에 추가하여 Git에 커밋하지 마세요
- 서버의 `.env` 파일 권한을 제한하세요: `chmod 600 .env`
- MongoDB URI에 비밀번호가 포함되어 있으므로 주의하세요

## 로컬 테스트 (PowerShell)

```powershell
# 환경 변수 설정
$env:MONGODB_URI = "mongodb://admin:virunInterPdpClouD%232025@3.36.118.9:27017/?directConnection=true&authSource=admin"

# 서버 실행
cd code
python app.py
```
