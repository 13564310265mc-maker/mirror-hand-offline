# Mirror Hand Offline · 双目手部跟踪切换评估

When a tracker switches from a cropped hand region to a full image, do the landmarks jump? Compare two tracking runs on the same stereo frames, using only Python 3.10+ and its standard library.

这个工具源自镜像康复机械手研究中的一个问题：从局部跟踪切回全图时，关键点会偏移多少？它只分析已有的二维坐标，不连接摄像头或控制设备。仓库只包含人工生成的轨迹。

## Quick start / 快速运行

~~~sh
python compare.py examples/baseline.csv examples/candidate.csv
python -m unittest -v
~~~

~~~json
{"shared": 2, "evaluated": 1, "excluded": 1, "baseline_p95_px": 6.0, "candidate_p95_px": 2.0}
~~~

Run `python demo.py` to regenerate both example files. Frame 2 has a known horizontal displacement of 6 px in the baseline and 2 px in the candidate. Frame 5 is excluded because frame 6 is missing. These numbers check the calculation only.

示例在第 2 帧人为加入水平偏移。第 5 帧也是切换点，但第 6 帧丢失，因此两版一起排除该次切换。输出仅用于核对算法，不能据此判断实际跟踪效果。

## Compare your own runs / 输入格式

Pass two UTF-8 CSV paths in baseline, candidate order. Use one row per synchronized stereo pair and the same pixel coordinate system in both runs. Extra columns are ignored.

| Column | Meaning |
| --- | --- |
| t_s | Strictly increasing seconds, identical across runs / 对齐时间戳 |
| switch | 1 at a tracking switch, otherwise 0 / 切换标记 |
| tracked | 1 for a complete pair, 0 for missing tracking / 跟踪状态 |
| L0_u,L0_v … L20_u,L20_v and R0_u,R0_v … R20_u,R20_v | 21 pixel positions per view. Leave blank on untracked rows / 两路二维坐标，失跟保留空行及时间和标记 |

For every shared switch with three complete frames in both runs, measure the Euclidean distance from each point to the midpoint of its previous and next positions. Pool 42 distances per switch per run and report the inclusive 95th percentile in pixels. No usable switches yields null. Check the excluded count before comparing scores.

该指标使用未来帧，仅限离线评分。它按帧取中点，适合近似等间隔采样。真实加速度和采样抖动也会增大结果。较低的数值不能证明定位更准确，也不能说明临床效果。

## Contributing

Report a reproducible issue with a synthetic example, Python version, command and expected output. For changes, include a regression test and run the suite above. Keep recordings, participant data, calibration and local reports out of issues and commits.

MIT licensed. See [LICENSE](LICENSE).
