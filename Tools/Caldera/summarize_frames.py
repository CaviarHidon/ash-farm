"""Compare repeatable captures without mistaking percentiles for averages or claiming a GPU benchmark."""
from pathlib import Path
import json
import sys


def build(first,second,repeat=None,*intermediate):
    target=Path(__file__).resolve().parents[2]/"Docs/Caldera"
    captures=[]
    inputs=[(first,"before"),(second,"after")]
    if repeat:
        inputs.append((repeat,"repeat"))
    inputs.extend((src,f"interim{i}") for i,src in enumerate(intermediate,1))
    for src,name in inputs:
        if not src:
            continue
        data=json.loads(Path(src).read_text(encoding="utf-8"))
        assert data["result"]=="PASS" and all(c["actual"]==c["expected"] for c in data["checks"])
        (target/f"frames-{name}.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
        captures.append(data)
    assert len({c["engine"] for c in captures})==1
    a,b=[d["segments"] for d in captures[:2]]
    labels={"farm":"农场生活区","city":"城区高空","road":"04 引道","basin":"旧盆地主路"}
    report=["# Main 帧时间对照","",
            "在同一台电脑、UE "+captures[0]["engine"].split("-")[0]+" 上用 D3D12 后台渲染 Main。每次启动独立编辑器进程，预热 60 帧后以固定坐标走两遍。第一圈包含首次抵达时的流送，第二圈查看资源已载入后的波动。两次都沿用项目画质设置。",
            "",
            "基线含原三座首领和材质升级。复测包含六座附属建筑、三片新增地形、巡哨、动效及运行时优化。数据是编辑器 Slate 回调的墙钟间隔，受后台程序、引擎派生数据缓存和着色器编译影响。未清空磁盘缓存。差异无法单独归因于某项改动，也不能直接预测打包版帧率。",
            "", "表中均为优化前 → 复测。时间单位为毫秒。P95 是 95% 的采样间隔没有超过的时长。",""]
    for lap in "12":
        report+=["## 第"+lap+"圈","","| 区域 | 采样帧数 | 中位数 | P95 | 最长 | 超过 50 毫秒的帧 |",
                 "|---|---:|---:|---:|---:|---:|"]
        def cmp(key,stat):
            return str(a[key][stat])+" → "+str(b[key][stat])
        for prefix,label in labels.items():
            k=prefix+lap
            assert a[k]["frames"]==b[k]["frames"]
            report.append("| "+label+" | "+str(a[k]["frames"])+" | "+" | ".join(
                cmp(k,s) for s in ["p50_ms","p95_ms","max_ms","over_50ms"])+" |")
        totals=[sum(t[p+lap]["over_50ms"] for p in labels) for t in (a,b)]
        report+=["",f"四段路线共 740 帧，超过 50 毫秒的帧数从 {totals[0]} 变为 {totals[1]}。","",
                 "另测观测宫首领出场，P95 为 "+cmp("boss"+lap,"p95_ms")+" 毫秒。第一笔记录合并了 E 输入的三个回调间隔，之后为 90 个单帧间隔。这组数据单列，不计入移动路线总数。",""]
    if repeat:
        c=captures[2]["segments"]
        report+=["## 再次独立启动验证","",
                 "沿用复测版本和坐标。保留两次结果，以便区分偶发长帧与持续慢帧。下表只列最近一次运行，序号从 1 开始。","",
                 "| 圈次 | 区域 | P95 | 最长 | 超过 50 毫秒的帧 | 段内序号 |",
                 "|---:|---|---:|---:|---:|---|"]
        for lap in "12":
            for prefix,label in labels.items():
                k=prefix+lap
                assert a[k]["frames"]==c[k]["frames"]
                frames=captures[2].get("intervals_ms",{}).get(k,[])
                indices="、".join(str(i) for i,t in enumerate(frames,1) if t>50)
                report.append(f"| {lap} | {label} | {c[k]['p95_ms']} | {c[k]['max_ms']} | {c[k]['over_50ms']} | {indices or '—'} |")
            report+=["",f"第 {lap} 圈超过 50 毫秒的帧共 {sum(c[p+lap]['over_50ms'] for p in labels)} 帧。",""]
            if lap=="1":
                report+=["| 圈次 | 区域 | P95 | 最长 | 超过 50 毫秒的帧 | 段内序号 |","|---:|---|---:|---:|---:|---|"]
        report+=["[独立重跑逐帧数据](frames-repeat.json) · 复现这部分时将重跑报告作为第三个参数传入。",""]
    if intermediate:
        report+=["## 04 引道排查记录","",
                 "中间版本已加入领地与首领预加载。此后又将逐潮鳐的身体、尾部、左右鳍加入异步加载队列。下表保留中间结果。等待次数按各次启动日志中包含 `Waiting on static mesh` 和 `SM_Drifter_` 的行数计算，缺少相邻的同名日志时留空。每行对应一条等待记录，不能直接换算成卡顿帧数。","",
                 "| 版本与数据 | 首圈引道 P95 | 首圈最长 | 二圈最长 | 首圈全程超过 50 毫秒 | 二圈全程超过 50 毫秒 | 逐潮鳐等待记录 |",
                 "|---|---:|---:|---:|---:|---:|---:|"]
        versions={"before":"基线","after":"最终版","repeat":"最终版重跑"}
        for i in [0,*range(3,len(inputs)),1,2]:
            src,name=inputs[i]
            log=Path(src).parent.with_suffix(".log")
            waits=sum("Waiting on static mesh" in s and "SM_Drifter_" in s for s in
                      log.read_text(encoding="utf-8",errors="replace").splitlines()) if log.exists() else "—"
            t=captures[i]["segments"]
            values=[t["road1"]["p95_ms"],t["road1"]["max_ms"],t["road2"]["max_ms"]]
            values.extend(sum(t[p+lap]["over_50ms"] for p in labels) for lap in "12")
            row=" | ".join(map(str,values+[waits]))
            report.append(f"| [{versions.get(name,'中间版本 '+str(i-2))}](frames-{name}.json) | {row} |")
        report+=["","复现此表时在前三个参数后依次传入各中间版本的报告路径。",""]
    report+=["## 复测方法","",
             "关闭其他 UE 实例，启用 PythonScriptPlugin 和 EditorScriptingUtilities，在专用编辑器进程打开 Main。停止 Play 时执行 [measure_play.py](../../Tools/Caldera/measure_play.py)，默认结果位于 `Saved/FrameCheck/frames.json`。脚本会开启独立测试局、按固定轨迹切换区域并退出 Play。用两个报告路径作为参数运行 [summarize_frames.py](../../Tools/Caldera/summarize_frames.py) 即可重新生成此页。","",
             "[基线明细](frames-before.json) · [复测明细](frames-after.json) · [交互与碰撞记录](main-pie.json)"]
    (target/"FrameTimes.md").write_text("\n".join(report)+"\n",encoding="utf-8")


if __name__=="__main__":
    build(*sys.argv[1:])
