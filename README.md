# NuTech Digital — DevSecOps UAS (Kelompok 3)


Repositori resmi **UAS DevOpsSec (`KBTI210102`) — STT Terpadu Nurul Fikri**.


## Anggota Kelompok 3
1. Ryandra Athaya Saleh — Repo, GitHub & Arsitektur *(a)*
2. Ikhsan Rabbani — App FastAPI + PostgreSQL + Unit Test
3. Alexander — Docker Multi-Stage, Nginx & Compose *(e)*
4. Danish — CI Pipeline GitHub Actions & Slack *(b)*
5. Salman — SAST SonarQube & Remediasi 3 Kerentanan *(b + Bab 5)*
6. Ahmad Wildan — Ansible & Ansible Vault *(c)*
7. M. Faras — CD Pipeline, Production Gate & Auto-Rollback *(d)*
8. Fatudin Wicaksono — Prometheus, Alertmanager & Grafana *(f)*
9. Fahmi Radiansyah — ELK Stack & Filebeat *(g)*


## Ringkasan Port Layanan Lokal
| Komponen | URL / Port |
|---|---|
| Staging API (Nginx) | `http://localhost:8081` |
| Production API (Nginx) | `http://localhost:8080` |
| SonarQube Lokal | `http://localhost:9000` |
| Prometheus Utama | `http://localhost:9090` *(compose staging `9091`, prod `9092`)* |
| Alertmanager | `http://localhost:9093` |
| Grafana (8 panel) | `http://localhost:3000` |
| node-exporter / cAdvisor / nginx-exporter | `9100` / `8082` / `9113` |
| Elasticsearch / Logstash / Kibana | `9200` / `5044` / `5601` |


## Menjalankan Lokal (Ringkas)
1. Siapkan `.env` dari `.env.example` dan isi password lokal (termasuk `SONAR_DB_PASSWORD`).
2. Buat shared network: `docker network create nutech-net`
3. Jalankan test: `.venv/bin/ruff check app tests && .venv/bin/pytest`
4. Jalankan stack:
   - SonarQube: `docker compose -p sonar -f sonar/docker-compose.sonarqube.yml up -d`
   - Staging/Prod via Ansible: `ansible-playbook ansible/provision.yml -i ansible/inventory/staging --vault-password-file .vault_pass` lalu `deploy.yml`
   - Monitoring: `docker compose -p nutech-monitoring -f monitoring/docker-compose.monitoring.yml up -d`
   - ELK: `docker compose -p nutech-elk -f elk/docker-compose.elk.yml up -d`


## Cara Trigger Pipeline
- **CI:** otomatis saat `push` ke `develop`/`main` atau `pull_request` ke `develop`/`main`.
- **CD Staging:** otomatis saat `push` ke `develop` atau `main`.
- **CD Production Gate:** otomatis berhenti menunggu approval manual saat `push` ke `main` atau `workflow_dispatch`.
- **Simulasi Auto-Rollback:** GitHub → Actions → CD Pipeline → Run workflow → centang `simulate_prod_failure`.

## test
docker compose up -d --force-recreate prometheus 