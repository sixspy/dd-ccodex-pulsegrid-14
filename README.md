# PulseGrid（47）— 变电站远动调度台

**所属领域**：系统与存储
**子方向**：畸形字节流 · 电力远动
**帧机理**：IEC 60870-5-104 APCI/ASDU

调度台是一整屏：顶上当班条（含齐套灯），左侧间隔树，中间字节入流和即时译码，底下遥测册、隔离廊、链路窗、负载板。

## 越阈口径（pulsegrid-14 · 拍板单选不改口）

高频畸形字节流洪泛使解码载荷越当班红线时，本台固定执行 **甲路径 · 熔断拒流**：

- 本窗译码帧数越红线的一瞬间闸口闩锁熔断，齐套灯熄灭，不再复绿；
- 越阈批次与其后所有批次全数丢弃，不落箱、不进隔离廊、不留缓冲副本；
- 遥测册停止净增；负载板读数如实越阈，绝不把超限流量渲染成健康态；
- 熔断与拒流批次只记闸口账（`load_governor` / `load_events`），重启后依旧拒流；
- 两路洪峰并发由闸门锁串行，过闸译码永不越红线，杜绝双双写成正式净增。

调参：`PULSEGRID_DECODE_REDLINE`（当班红线，帧/窗，默认 256）、
`PULSEGRID_LOAD_WINDOW`（计量窗秒数，默认 10）。

## PG-LOAD-14 现场压力复现

```bash
python scripts/stress_pg_load_14.py            # 拒写尾延迟预算默认 p99 ≤ 200ms
python scripts/stress_pg_load_14.py --budget-ms 150
```

脚本自拉真实服务进程，两路洪峰并发压入畸形混合流，核对负载阈值面、
齐套状态灯、遥测册三面同口径，并卡拒写尾延迟与进程零崩溃。

## 一键起

```bash
docker compose up -d --build
```

浏览器 http://127.0.0.1:15124  工牌 `grid01` / 口令 `grid01`

## 本地

```bash
pip install -r requirements.txt
set PULSEGRID_DB=data/pulsegrid.sqlite
set PYTHONPATH=backend
uvicorn pulsegrid.app:app --host 0.0.0.0 --port 15111
pytest -q
python scripts/count_loc.py
```
