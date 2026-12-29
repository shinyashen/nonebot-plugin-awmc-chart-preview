"""TOUCH 绘制组排序。移植自 Lxns-Network 031dc81，见 LICENSE.lxns。"""

from .constants import _TOUCH_ZONES, _TOUCH_SORT_SENTINELS


def _sort_key(layer: int, order: int) -> int:
    """两段有符号 16 位数偏移后拼接为无符号键。"""
    return ((layer + 32768) << 16 | (order + 32768) & 0xFFFF) & 0xFFFFFFFF


def sort_draw_group(rows: list) -> None:
    """相等键在原生分区过程中也会交换，不能用稳定排序替代。"""

    def swap(a, b):
        rows[a], rows[b] = rows[b], rows[a]

    def three(a, b, c):
        if rows[b][0] < rows[a][0]:
            swap(a, b)
        if rows[c][0] < rows[b][0]:
            swap(b, c)
        if rows[b][0] < rows[a][0]:
            swap(a, b)

    def heap(start, count):
        def adjust(hole, length, value):
            top = hole
            child = hole * 2 + 2
            while child < length:
                if rows[start + child][0] < rows[start + child - 1][0]:
                    child -= 1
                rows[start + hole] = rows[start + child]
                hole = child
                child = 2 * hole + 2
            if child == length:
                rows[start + hole] = rows[start + child - 1]
                hole = child - 1
            while hole > top:
                parent = (hole - 1) // 2
                if rows[start + parent][0] >= value[0]:
                    break
                rows[start + hole] = rows[start + parent]
                hole = parent
            rows[start + hole] = value

        for i in reversed(range(count // 2)):
            adjust(i, count, rows[start + i])
        for length in range(count - 1, 0, -1):
            swap(start, start + length)
            adjust(0, length, rows[start])

    def sort(first, end, ideal):
        while end - first >= 32:
            if ideal <= 0:
                heap(first, end - first)
                return
            last = end - 1
            mid = (last + first) // 2
            if last - first > 64:
                step = (last - first) // 8
                three(first, first + step, first + 2 * step)
                three(mid - step, mid, mid + step)
                three(last - 2 * step, last - step, last)
                three(first + step, mid, last - step)
            else:
                three(first, mid, last)
            swap(mid, last)
            pivot = rows[last][0]
            i = p = first - 1
            j = q = last
            while True:
                i += 1
                while i != last and rows[i][0] < pivot:
                    i += 1
                j -= 1
                while j != first and pivot < rows[j][0]:
                    j -= 1
                if i >= j:
                    break
                swap(i, j)
                if rows[i][0] == pivot:
                    p += 1
                    swap(p, i)
                if rows[j][0] == pivot:
                    q -= 1
                    swap(q, j)
            swap(i, last)
            left = i - 1
            right = i + 1
            for k in range(first, p):
                swap(k, left)
                left -= 1
            for k in range(last - 1, q, -1):
                swap(k, right)
                right += 1
            ideal = ideal // 2 + ideal // 4
            if left + 1 - first < end - right:
                sort(first, left + 1, left + 1 - first)
                first = right
            else:
                sort(right, end, end - right)
                end = left + 1
        for i in range(first + 1, end):
            while i > first and rows[i][0] < rows[i - 1][0]:
                swap(i, i - 1)
                i -= 1

    sort(0, len(rows), len(rows))


class TouchDrawOrder:
    """只缓存部件次序，每帧调用当帧的绘制函数。"""

    def __init__(self):
        self.signature = ()
        self.parts: list[dict] = []

    def resolve(self, notes):
        ordered = sorted(
            notes,
            key=lambda n: (
                "C" if n["position"].startswith("C") else n["position"],
                -n["registeredAtMs"],
                -n["sourceIndex"],
            ),
        )
        signature = tuple(
            (n["position"], n["sourceIndex"], n["isHold"]) for n in ordered
        )
        if signature == self.signature:
            return self.parts
        parts = []
        for zone in _TOUCH_ZONES:
            group = [entry for entry in signature if entry[0].startswith(zone)]
            if not group:
                continue
            rows: list[tuple[int, int | None, str | None]] = [
                (0, None, None),
                (0xFFFFFFFF, None, None),
            ]
            for num in range(1, 2 if zone == "C" else 9):
                for pos, src, hold in group:
                    if zone != "C" and pos != f"{zone}{num}":
                        continue
                    layer = 4 if hold else 3
                    offsets = (3, 2, 2 if hold else 1, 1 if hold else 2, 1)
                    for part, offset in zip(
                        ("center", "petal-0", "petal-1", "petal-2", "petal-3"),
                        offsets,
                        strict=True,
                    ):
                        rows.append((_sort_key(layer, offset - src), src, part))
                    if not hold:
                        rows.append((_sort_key(layer, 4 - src), src, None))
                    rows.append((_sort_key(5, 2 - src), src, None))
                    if hold:
                        rows.append((_sort_key(layer, -1 - src), src, "gauge"))
                rows.extend((key, None, None) for key in _TOUCH_SORT_SENTINELS)
            sort_draw_group(rows)
            parts.extend(
                {"sourceIndex": src, "part": part, "groupOrder": i}
                for i, (_, src, part) in enumerate(rows, 1)
                if part is not None
            )
        self.signature = signature
        self.parts = parts
        return parts

    def flush(self, commands):
        callbacks = {c["sourceIndex"]: c["draw"] for c in commands}
        for row in self.resolve(commands):
            callbacks[row["sourceIndex"]](row["part"])
