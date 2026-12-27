```markdown
# NuTech Digital — Arsitektur Sistem DevSecOps (Kelompok 3)


Platform e-commerce REST API berbasis **FastAPI + PostgreSQL** dengan pipeline DevSecOps lengkap: GitFlow, GitHub Actions (Self-Hosted Runner), SonarQube lokal, Ansible + Vault, Docker Multi-Stage, Prometheus/Alertmanager/Grafana, dan ELK Stack + Filebeat.


## Diagram Arsitektur End-to-End


```mermaid
flowchart LR
    Dev["Developer (GitFlow)"] -->|Push / PR| GH["GitHub Repo"]
    GH -->|Trigger| GHA["GitHub Actions (Self-Hosted Runner)"]
    GHA --> SQ["SonarQube Lokal (:9000)"]
    GHA --> ANS["Ansible + Vault"]
    ANS --> STG["Staging (:8081)"]
    ANS -->|Production Gate| PRD["Production (:8080)"]
    STG & PRD -->|/metrics| PROM["Prometheus (:9090) + Alertmanager (:9093)"]
    PROM --> GRAF["Grafana (:3000, 8 Panel)"]
    STG & PRD -->|docker-log-bridge + Filebeat| LOG["Logstash (:5044)"]
    LOG --> ES["Elasticsearch (:9200)"]
    ES --> KIB["Kibana (:5601, 5 Viz + Alert)"]
```