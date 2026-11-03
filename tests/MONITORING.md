# Smoke test monitoring

Dari root repo di PowerShell, jalankan collector CTFd dengan database in-memory dan akun fixture pada jaringan Docker terpisah:

```powershell
$env:TECART_MONITOR_URL='http://collector:8000/tecart-monitor/ingest'
$env:TECART_MONITOR_KEY='smoke-test-only-00000000000000000000000000000000'
$env:WEB_PORT='18080'
$env:TCP_PORT='18137'
docker compose -p tecart-monitor-smoke -f deploy/monitoring/compose.yml -f tests/monitoring.compose.yml up -d
# Tunggu collector siap menerima request.
docker compose -p tecart-monitor-smoke -f deploy/monitoring/compose.yml -f tests/monitoring.compose.yml exec -T collector python monitoring_stack_check.py
docker compose -p tecart-monitor-smoke -f deploy/monitoring/compose.yml -f tests/monitoring.compose.yml down
Remove-Item Env:TECART_MONITOR_URL, Env:TECART_MONITOR_KEY, Env:WEB_PORT, Env:TCP_PORT
```

Check memeriksa tema final, penolakan submit tanpa bukti, submit lengkap, submission lama tanpa user, serta 50 request HTTP bersamaan dan koneksi TCP. Metadata harus masuk panel admin, cocok dengan IP peserta, dan membuang query string serta header IP palsu. Log dan offset pengujian tersimpan di `deploy/monitoring/.data/smoke-*`; gunakan direktori kosong saat mengulang dengan collector baru.
