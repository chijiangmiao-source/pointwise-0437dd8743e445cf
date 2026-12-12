# Dubroll 配音工作卷

仓库提供录音工作卷、锁版交卡和离卷接班所用的 Python 库。使用 Python 3.9 或更新版本的标准库。在仓库根目录运行命令。运行入口登记在 `.pointwise-runtime.json`。

## 运行

- `python3 -B -m dubroll.demo` 展示回贴中断、正常交班对照和事故卷的实际核听结果。
- `python3 -B -m checks.reproduce` 核对事故卷的原声、原录号、接缝和夜班续贴，发现业务偏差时以非零状态退出。
- `python3 -B -m unittest discover -s tests -v` 运行全部回归。

这些命令在临时目录建立独立工作卷。故障演练由父进程监督子进程，在实写事件到达时强停子进程，再从原目录重开。演练需要可写的临时目录和 POSIX 进程信号。

## 日常工作

```python
from dubroll import Roll, Card, deliver, play, takeover
from checks.fixtures import SPEECH

roll = Roll('day')
roll.record(SPEECH)
p = roll.point()
roll.paste(p, 0, 1, 1)
approved = roll.lock()
card_path = deliver(roll)
raw = play(card_path)
report = Card(card_path).point().listen()
night = takeover(card_path, 'night')
```

示例用全新的 `day` 和 `night` 目录。重新打开已有工作卷使用 `Roll(directory)`，已有录音无需再次录入。工作卷由一个开卷实例服务，实例可供编辑线程和交卡线程共同使用。

## 编辑和核听

`record(pcm)` 接收两分钟的单声道原录字节。空卷核听或锁版抛出 `Unrecorded`。原录长度错误抛出 `ValueError`。重复录入抛出 `FileExistsError`。

`point()` 取得工作轨读点。`paste(point, start, count, dest)` 从该读点的 `start` 帧起取 `count` 帧，覆盖工作轨从 `dest` 起的同样帧数。返回签收序号。帧位置从零开始。越界、无效长度、已关闭或其他工作卷的读点抛出 `ValueError`。补音超额抛出 `NoSpace`。拒收不改变工作轨。`point.close()` 结束该读点的使用。

`point.listen()` 交回 `ids`、`pcm`、`jump`、`relisten`，依次为按轨道排列的原录帧号元组、完整小端原声字节、最大相邻跳差和复听标志。原录号不同的帧即使样值相同，也仍是不同的原录帧。

## 交卡

`lock()` 锁定本卷送审轨并返回送审读点。重复调用取得同一次锁版。`deliver(roll)` 办理本卷交卡，没有预先锁版时以本次开工为锁版时刻。返回已生效的 `review.card` 路径。同一交卡中断后从原目录续办，交卡已经生效时可再次领取该卡。

`play(path)` 只从卡首顺序取出两分钟裸音。`Card(path).review()` 和 `Card(path).point()` 分别取得送审与接班读点。`takeover(path, directory)` 只凭卡在新的空目录接续剪辑，返回可继续回贴的工作卷。卡损坏时抛出 `BadMedia`，引用的原声不可取得时抛出其子类 `MissingAudio`。

## 实写观测

`Roll(directory, hook=callback)` 可接收设备事件。事件的 `name` 和 `size` 为事件名和当时打开文件的实际字节数。`paste.half`、`paste.durable` 对应本笔回贴半写和已持久签收未回执。`press.half` 对应交卡页已实写前2048字节。`card.durable` 对应交付生效且尚未回执。回调可在相应事件处暂停或强停执行进程。`roll.io.total('paste')` 累计本实例归于回贴的工作卷写入字节，单笔取调用前后差值。卡容量按整张卡的实际字节数计算。

## 对白样例

`checks.fixtures.SPEECH` 前五帧各为恒值100、1500、200、300、400，其余为200。事故卷先用第0帧覆盖第1帧后锁版，交卡途中取原读点第1至2帧覆盖第2至3帧，再取新读点第2至3帧覆盖第3至4帧。送审前五帧应为 `[0, 0, 2, 3, 4]`，工作轨前五帧应为 `[0, 0, 1, 1, 2]`。正常对照只将锁版前首次覆盖的位置改为第4帧。
