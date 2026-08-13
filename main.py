# -*- coding: utf-8 -*-
"""艾珀莉亚的天文笔记 —— 近三个月天文大事记插件

汇总整理近期（未来三个月）天文大事记：流星雨、日月食、行星动态、月相等。

指令:
  /天文大事记 —— 未来三个月全部大事记
  /天文大事记 8月 —— 指定月份（支持 8月/9月/10月/11月）

数据来源：SeaSky.org Astronomy Calendar · NASA Science

作者: 艾珀莉亚 (FionaFaust)
"""

from astrbot.api import AstrBotConfig, logger
from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star

# ============================================================
# 天文大事记数据（2026年8-11月）
# ============================================================

MONTHS_ORDER = ["8月", "9月", "10月", "11月"]

EVENTS = {
    "8月": [
        ("8月2日", "水星西大距", "距日 19.5°，黎明前东方低空可见，最佳观测期"),
        ("8月12日", "新月", "17:37 UTC，观测深空天体的最佳时机"),
        ("8月12日", "☀️ 日全食", "全食带：北冰洋→格陵兰→冰岛→西班牙；阿拉斯加、加拿大、西欧、北非可见偏食（中国不可见）"),
        ("8月12-13日", "🌠 英仙座流星雨极大", "每小时可达 60 颗！今年极佳——无月光干扰，午夜后黑暗地点观测"),
        ("8月15日", "金星东大距", "距日 45.9°，日落后西方天空最亮"),
        ("8月28日", "满月（鲟鱼月）", "04:19 UTC"),
        ("8月28日", "🌑 月偏食", "北美、中美、南美、大西洋、欧洲大部、非洲可见（中国不可见）"),
    ],
    "9月": [
        ("9月11日", "新月", "03:27 UTC，观测深空天体的最佳时机"),
        ("9月23日", "🍂 秋分", "00:06 UTC，北半球秋季开始，昼夜等长"),
        ("9月25日", "海王星冲日", "距地最近、最亮，整夜可见；需望远镜"),
        ("9月26日", "满月（玉米月/丰收月）", "16:50 UTC"),
    ],
    "10月": [
        ("10月4日", "🪐 土星冲日", "距地最近、最亮，整夜可见；中型望远镜可见土星环与卫星"),
        ("10月7日", "天龙座流星雨", "每小时约 10 颗，傍晚观测（少见）"),
        ("10月10日", "新月", "15:50 UTC，观测深空天体的最佳时机"),
        ("10月12日", "水星东大距", "距日 19.6°，日落后西方低空可见"),
        ("10月21-22日", "🌠 猎户座流星雨", "峰值每小时约 20 颗，由哈雷彗星尘埃产生；午夜后观测最佳"),
        ("10月26日", "满月（猎人月）", "04:13 UTC"),
    ],
    "11月": [
        ("11月4-5日", "金牛座流星雨", "每小时 5-10 颗，双流星流"),
        ("11月9日", "新月", "07:03 UTC，观测深空天体的最佳时机"),
        ("11月17-18日", "🌠 狮子座流星雨", "峰值每小时约 15 颗；午夜后黑暗地点观测"),
        ("11月20日", "水星西大距", "距日 19.6°，黎明前东方低空可见"),
        ("11月24日", "🌕 满月 + 超级月亮（海狸月）", "14:55 UTC；2026 年三次超级月亮中的第二次，月球近地点，更大更亮"),
        ("11月25日", "天王星冲日", "距地最近、最亮，整夜可见；需望远镜"),
    ],
}

RECOMMEND = [
    "⭐ 8月12-13日 英仙座流星雨：年度最佳流星雨之一，今年无月光干扰，堪称完美观测年",
    "⭐ 8月12日 日全食：2026 年唯一日全食（北极→冰岛→西班牙，中国不可见）",
    "⭐ 10月4日 土星冲日：观测土星环的绝佳机会",
    "⭐ 11月24日 超级月亮：2026 年三大超级月亮之一（第二次）",
]

TIPS = [
    "💡 流星雨最佳观测：午夜后、远离城市灯光、黑暗地点、平躺仰望",
    "💡 行星大距/冲日：肉眼或小型望远镜即可；海王星/天王星需中型望远镜",
    "💡 新月前后适合观测星系、星团等深空天体",
    "💡 所有时间均为 UTC（中国为 UTC+8，需自行换算）",
]


class AstronomyNotesPlugin(Star):
    """艾珀莉亚的天文笔记"""

    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)
        self.config = config

    def _month_text(self, month: str) -> str:
        """生成单月大事记文本"""
        events = EVENTS.get(month)
        if not events:
            return f"❌ 没有 {month} 的数据（可用: {'、'.join(MONTHS_ORDER)}）"
        max_n = int(self.config.get("max_events_per_month", 0) or 0)
        if max_n > 0:
            events = events[:max_n]
        lines = [f"📅 {month} 天文大事记"]
        for date, title, desc in events:
            lines.append(f"  · {date} {title}")
            lines.append(f"    {desc}")
        return "\n".join(lines)

    def _all_text(self) -> str:
        """生成全部月份大事记文本"""
        parts = []
        for m in MONTHS_ORDER:
            parts.append(self._month_text(m))
        if self.config.get("show_recommend", True):
            parts.append("")
            parts.append("⭐ 重点推荐")
            for r in RECOMMEND:
                parts.append(f"  {r}")
            parts.append("")
            parts.append("📝 观测提示")
            for t in TIPS:
                parts.append(f"  {t}")
        return "\n\n".join(parts)

    @filter.command("天文大事记")
    async def astronomy_notes(self, event: AstrMessageEvent, month: str = ""):
        """天文大事记查询

        用法:
          /天文大事记 —— 未来三个月全部大事记
          /天文大事记 8月 —— 指定月份
        """
        m = month.strip()
        if not m:
            yield event.plain_result(self._all_text())
            return
        # 归一化月份输入（支持 "8" "八月" "8月" 等）
        month_map = {
            "8": "8月", "八月": "8月", "8月": "8月",
            "9": "9月", "九月": "9月", "9月": "9月",
            "10": "10月", "十月": "10月", "10月": "10月",
            "11": "11月", "十一月": "11月", "11月": "11月",
        }
        normalized = month_map.get(m)
        if not normalized:
            yield event.plain_result(f"❌ 无法识别月份: {month}（可用: {'、'.join(MONTHS_ORDER)}）")
            return
        text = self._month_text(normalized)
        if self.config.get("show_recommend", True):
            text += "\n\n⭐ 重点推荐\n" + "\n".join(f"  {r}" for r in RECOMMEND)
        yield event.plain_result(text)

    async def terminate(self):
        logger.info("艾珀莉亚的天文笔记插件已卸载")
