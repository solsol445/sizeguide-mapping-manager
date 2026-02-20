# 서버 재빌드 가이드

기존 컨테이너와 이미지를 삭제하고 새로 빌드하는 방법입니다.

## 서버에서 실행할 명령어

### 1. 기존 컨테이너 중지 및 삭제

```bash
cd /var/www/ck-size-chart-api/deploy

# 컨테이너 중지 및 삭제
docker compose down ck-size-chart-api-stg
docker compose down ck-size-chart-api-prd

# 또는 모든 서비스 중지
docker compose down
```

### 2. 기존 이미지 삭제 (선택사항)

```bash
# 특정 이미지 삭제
docker rmi ck-size-chart-api:staging
docker rmi ck-size-chart-api:prod

# 모든 ck-size-chart-api 이미지 삭제
docker images | grep ck-size-chart-api | awk '{print $3}' | xargs docker rmi -f
```

### 3. 프로젝트 최신화 (Git 사용 시)

```bash
cd /var/www/ck-size-chart-api
git pull
```

### 4. 새 이미지 빌드

```bash
# 프로젝트 루트로 이동
cd /var/www/ck-size-chart-api

# Staging 이미지 빌드
docker build -f deploy/Dockerfile -t ck-size-chart-api:staging .

# Production 이미지 빌드 (필요한 경우)
docker build -f deploy/Dockerfile -t ck-size-chart-api:prod .
```

### 5. 서비스 시작

```bash
cd /var/www/ck-size-chart-api/deploy

# Staging 서비스 시작
docker compose up -d ck-size-chart-api-stg

# Production 서비스 시작 (필요한 경우)
docker compose up -d ck-size-chart-api-prd
```

### 6. 상태 확인

```bash
# 컨테이너 상태 확인
docker compose ps

# 로그 확인
docker compose logs -f ck-size-chart-api-stg

# 헬스 체크
curl http://localhost:4010/health
```

## 한 번에 실행 (권장)

모든 과정을 한 번에 실행하는 명령어:

```bash
cd /var/www/ck-size-chart-api/deploy && \
docker compose down && \
cd .. && \
docker build -f deploy/Dockerfile -t ck-size-chart-api:staging . && \
cd deploy && \
docker compose up -d ck-size-chart-api-stg && \
docker compose ps && \
docker compose logs --tail=20 ck-size-chart-api-stg
```

## 참고사항

- 컨테이너를 삭제해도 볼륨(`xlsx`, `log`)은 유지됩니다.
- 볼륨도 함께 삭제하려면 `docker compose down -v`를 사용하세요.
- 기존 데이터를 보존하려면 볼륨 삭제는 하지 마세요.